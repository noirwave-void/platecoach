"""ML-08B algorithms. Observed ratings only; no cross-source label pooling."""
from dataclasses import dataclass
import time
import numpy as np
from scipy import sparse
from sklearn.feature_extraction import FeatureHasher
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import Ridge
from sklearn.decomposition import TruncatedSVD
from sklearn.ensemble import HistGradientBoostingRegressor


@dataclass
class Ratings:
    user: np.ndarray
    item: np.ndarray
    rating: np.ndarray
    partition: str

    def subset(self, mask):
        return Ratings(self.user[mask], self.item[mask], self.rating[mask], self.partition)


def training_only(rows):
    if rows.partition != 'train' or not len(rows.rating):
        raise ValueError('nonempty training partition required')
    if not np.all(np.isfinite(rows.rating) & (rows.rating >= 1) & (rows.rating <= 5)):
        raise ValueError('original-scale explicit ratings required')


def clip(values):
    return np.clip(values, 1., 5.)


def metric(y, pred, users):
    error = y - pred
    _, u = np.unique(users, return_inverse=True)
    count = np.bincount(u)
    return {'rows': len(y), 'users': len(count), 'mae': float(np.mean(np.abs(error))),
            'rmse': float(np.sqrt(np.mean(error ** 2))),
            'participant_macro_mae': float(np.mean(np.bincount(u, weights=np.abs(error))/count)),
            'participant_macro_rmse': float(np.mean(np.sqrt(np.bincount(u, weights=error**2)/count)))}


def paired_ci(y, a, b, users, draws=2000, seed=23):
    _, ix = np.unique(users, return_inverse=True)
    count = np.bincount(ix)
    delta = np.bincount(ix, weights=np.abs(y-a)-np.abs(y-b))/count
    rng = np.random.default_rng(seed)
    # Batch to keep 2,000 x tens-of-thousands resampling memory bounded.
    samples = np.concatenate([delta[rng.integers(len(delta), size=(min(20, draws-j),len(delta)))].mean(axis=1)
                              for j in range(0,draws,20)])
    return {'participant_macro_mae_gain': float(delta.mean()), 'lower': float(np.quantile(samples,.025)),
            'upper': float(np.quantile(samples,.975)), 'people': len(delta), 'draws': draws,
            'caveat': 'exploratory; users and recipes dependent; validation selection not corrected'}


class Bias:
    def fit(self, rows, nusers, nitems, config):
        training_only(rows); start=time.perf_counter();self.mean=float(rows.rating.mean())
        self.uc=np.bincount(rows.user,minlength=nusers);self.ic=np.bincount(rows.item,minlength=nitems)
        self.ur=np.bincount(rows.user,weights=rows.rating,minlength=nusers)
        self.ir=np.bincount(rows.item,weights=rows.rating,minlength=nitems)
        self.pop=np.bincount(rows.item,weights=(rows.rating>=4),minlength=nitems)
        self.u=np.zeros(nusers);self.i=np.zeros(nitems);reg=config['penalty']
        for step in range(config['iterations']):
            new_u=np.bincount(rows.user,weights=rows.rating-self.mean-self.i[rows.item],minlength=nusers)/(self.uc+reg)
            new_i=np.bincount(rows.item,weights=rows.rating-self.mean-new_u[rows.user],minlength=nitems)/(self.ic+reg)
            change=max(np.max(np.abs(new_u-self.u)),np.max(np.abs(new_i-self.i)))
            self.u,self.i=new_u,new_i
            if change<=config['max_change']:break
        residual=rows.rating-self.raw(rows.user,rows.item)
        self.info={'steps':step+1,'max_change':float(change),'converged':bool(change<=config['max_change']),
                   'objective_half_sum':float(.5*(residual@residual+reg*(self.u@self.u+self.i@self.i))),
                   'seconds':time.perf_counter()-start}
        return self

    def raw(self,u,i):return self.mean+self.u[u]+self.i[i]
    def predict(self,u,i):return clip(self.raw(u,i))


class ExplicitMF:
    """Mini-batch observed-loss SGD; missing matrix cells are never training rows."""
    def fit(self, rows, bias, config, seed=23):
        training_only(rows);start=time.perf_counter();self.bias=bias
        rng=np.random.default_rng(seed);k=config['factors']
        self.u=rng.normal(0,config['initializer_sd'],(len(bias.u),k)).astype('float32')
        self.i=rng.normal(0,config['initializer_sd'],(len(bias.i),k)).astype('float32')
        self.u[bias.uc==0]=0;self.i[bias.ic==0]=0;self.history=[]
        target=(rows.rating-bias.raw(rows.user,rows.item)).astype('float32')
        for epoch in range(config['epochs']):
            order=rng.permutation(len(target));lr=config['learning_rate']/(1+epoch/5)
            for begin in range(0,len(order),config['batch']):
                pos=order[begin:begin+config['batch']];ui=rows.user[pos];ii=rows.item[pos]
                a=self.u[ui].copy();b=self.i[ii].copy();e=target[pos]-np.sum(a*b,axis=1)
                np.add.at(self.u,ui,lr*(e[:,None]*b-config['regularization']*a))
                np.add.at(self.i,ii,lr*(e[:,None]*a-config['regularization']*b))
            residual=target-np.sum(self.u[rows.user]*self.i[rows.item],axis=1)
            objective=.5*(np.mean(residual**2)+config['regularization']*(
                np.sum(bias.uc[:,None]*self.u**2)+np.sum(bias.ic[:,None]*self.i**2))/len(target))
            if not np.isfinite(objective):raise ValueError('MF numerical failure')
            self.history.append({'epoch':epoch+1,'observed_objective':float(objective)})
        self.info={'seconds':time.perf_counter()-start,'epochs':self.history,
                   'convergence':'fixed bounded SGD budget; no convergence certificate'}
        return self

    def predict(self,u,i):
        return clip(self.bias.raw(u,i)+np.sum(self.u[u]*self.i[i],axis=-1))


def prior_history(rows,nusers,nitems):
    """Features for each train event exclude itself and every later train event."""
    training_only(rows);uc=np.zeros(nusers);ic=np.zeros(nitems);us=np.zeros(nusers);its=np.zeros(nitems)
    x=np.empty((len(rows.rating),4),dtype='float32');total=0.
    for j,(u,i,y) in enumerate(zip(rows.user,rows.item,rows.rating)):
        mean=total/j if j else 3.
        x[j]=[(us[u]+10*mean)/(uc[u]+10),(its[i]+10*mean)/(ic[i]+10),np.log1p(uc[u]),np.log1p(ic[i])]
        uc[u]+=1;ic[i]+=1;us[u]+=y;its[i]+=y;total+=y
    return x


def frozen_history(bias,u,i):
    u=np.broadcast_to(u,np.shape(i));i=np.asarray(i)
    return np.column_stack(((bias.ur[u]+10*bias.mean)/(bias.uc[u]+10),
                            (bias.ir[i]+10*bias.mean)/(bias.ic[i]+10),
                            np.log1p(bias.uc[u]),np.log1p(bias.ic[i]))).astype('float32')


class Content:
    def fit(self,rows,texts,numeric,bias,config,seed=23):
        training_only(rows);start=time.perf_counter();items=np.flatnonzero(bias.ic)
        self.hash=FeatureHasher(n_features=config['hash_dimensions'],input_type='string',alternate_sign=False,dtype=np.float32)
        counts=self.hash.transform(s.split('|') if s else [] for s in texts)
        self.idf=TfidfTransformer();self.idf.fit(counts[items]);text=self.idf.transform(counts).astype('float32')
        self.numeric_mean=np.nanmean(numeric[items],axis=0);self.numeric_scale=np.nanstd(numeric[items],axis=0)
        self.numeric_mean=np.nan_to_num(self.numeric_mean);self.numeric_scale=np.where(self.numeric_scale>1e-8,self.numeric_scale,1.)
        # A masked neutral feature code is not a replacement source nutrient value.
        self.numeric=np.column_stack((np.nan_to_num((numeric-self.numeric_mean)/self.numeric_scale),np.isnan(numeric))).astype('float32')
        self.matrix=sparse.hstack([text,sparse.csr_matrix(self.numeric)],format='csr')
        means=bias.ir[items]/bias.ic[items]
        args=dict(alpha=config['ridge_alpha'],solver='lsqr',tol=config['tolerance'],max_iter=config['max_iter'])
        self.ridge=Ridge(**args).fit(self.matrix[items],means,sample_weight=bias.ic[items])
        self.population=clip(self.ridge.predict(self.matrix))
        residual=rows.rating-bias.raw(rows.user,rows.item)
        residual_means=np.bincount(rows.item,weights=residual,minlength=len(texts))[items]/bias.ic[items]
        self.residual_ridge=Ridge(**args).fit(self.matrix[items],residual_means,sample_weight=bias.ic[items])
        self.residual=self.residual_ridge.predict(self.matrix)
        self.svd=TruncatedSVD(n_components=config['svd_components'],n_iter=config['svd_iterations'],random_state=seed)
        self.svd.fit(text[items]);self.compact=np.column_stack((self.svd.transform(text),self.numeric)).astype('float32')
        vocabulary=set(t for i in items for t in texts[i].split('|') if t)
        self.known_fractions=np.array([sum(t in vocabulary for t in s.split('|'))/len(s.split('|')) if s else 0. for s in texts])
        self.info={'seconds':time.perf_counter()-start,'training_unique_foods':len(items),'hash_dimensions':config['hash_dimensions'],
                   'ridge_iterations':self.ridge.n_iter_.tolist(),'residual_ridge_iterations':self.residual_ridge.n_iter_.tolist(),
                   'svd_variance_explained':float(self.svd.explained_variance_ratio_.sum()),
                   'missing_numeric_encoding':'training-centered neutral zero plus missingness indicator; source values not imputed',
                   'unsupported':'all unknown/empty input requires caller population fallback; hash collision is not semantic coverage'}
        return self

    def saveable(self):
        return {k:v for k,v in vars(self).items() if k not in ['matrix']}


def fit_boost(rows,content,bias,config):
    training_only(rows);start=time.perf_counter()
    x=np.column_stack((content.compact[rows.item],prior_history(rows,len(bias.u),len(bias.i))))
    model=HistGradientBoostingRegressor(**config,random_state=23)
    model.fit(x,rows.rating)
    return model,{'seconds':time.perf_counter()-start,'iterations':model.n_iter_,
                  'convergence':'bounded boosting rounds; no optimization convergence certificate',
                  'features':x.shape[1]}


def boost_predict(model,content,bias,u,i):
    return clip(model.predict(np.column_stack((content.compact[i],frozen_history(bias,u,i)))))


def support_panel(val,times,events,new_users,reserved,min_queries=3):
    from collections import defaultdict
    panels=[];by_user=defaultdict(list)
    for j in np.flatnonzero(new_users):by_user[int(val.user[j])].append(int(j))
    for user in sorted(by_user):
        ix=by_user[user]
        ix=sorted(ix,key=lambda j:(times[j],events[j]))
        if len(ix)<reserved+min_queries:continue
        support=np.array(ix[:reserved]);query=np.array(ix[reserved:])
        if times[support[-1]]>=times[query[0]]:continue
        panels.append((support,query))
    return panels


def calibrate(pred,ratings,support,query,count,shrink=5.):
    if set(support)&set(query):raise ValueError('support/query collision')
    if count>len(support):raise ValueError('insufficient support')
    adjustment=np.sum(ratings[support[:count]]-pred[support[:count]])/(count+shrink)
    return clip(pred[query]+adjustment)


def topk(scores,eligible,k=10):
    ids=np.flatnonzero(eligible)
    if not len(ids):return ids
    k=min(k,len(ids));cut=np.partition(scores[ids],-k)[-k]
    greater=ids[scores[ids]>cut];ties=ids[scores[ids]==cut][:k-len(greater)]
    ids=np.concatenate([greater,ties]);return ids[np.lexsort((ids,-scores[ids]))]
