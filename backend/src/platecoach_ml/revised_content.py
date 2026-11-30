"""ML-08 train-only TF-IDF and bounded regularized solvers; stdlib, no new dependencies."""
from collections import Counter,defaultdict
import math
import re
import time

from .core import checked_rows


def family_terms(name,family):
    words=re.findall(r'[^\W\d_]+',(name or '').casefold())
    if family=='word':
        return Counter(words+[' '.join(x) for x in zip(words,words[1:])])
    text=' '+' '.join(words)+' '
    return Counter(text[j:j+n] for n in [3,4,5] for j in range(max(0,len(text)-n+1)))


class Representation:
    def __init__(self,mode):
        self.mode=mode;self.families=[f for f in ['word','char','category'] if f in mode.split('_')]
        if not self.families:raise ValueError('unknown representation')

    def fit(self,items,features):
        self.idf={};self.categories=set()
        for family in self.families:
            if family=='category':
                self.categories={features[i].get('category') for i in items if features[i].get('category')};continue
            df=Counter()
            for i in sorted(items):df.update(family_terms(features[i].get('name',''),family).keys())
            self.idf[family]={t:math.log((1+len(items))/(1+n))+1 for t,n in sorted(df.items())}
        return self

    def vector(self,features):
        values={};scale=1/math.sqrt(len(self.families))
        for family in self.families:
            if family=='category':
                category=features.get('category')
                if category in self.categories:values['category:'+category]=scale
                continue
            tf=family_terms(features.get('name',''),family)
            raw={family+':'+t:(1+math.log(n))*self.idf[family][t] for t,n in tf.items() if t in self.idf[family]}
            norm=math.sqrt(sum(v*v for v in raw.values()))
            if norm:values.update({t:v/norm*scale for t,v in sorted(raw.items())})
        return values

    def export(self):return {'mode':self.mode,'idf':self.idf,'categories':sorted(self.categories)}

    @classmethod
    def load(cls,data):
        obj=cls(data['mode']);obj.idf=data['idf'];obj.categories=set(data['categories']);return obj


def dot(a,b):
    if len(a)>len(b):a,b=b,a
    return sum(v*b.get(k,0.) for k,v in a.items())


def cholesky(a,b):
    n=len(b);l=[[0.]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            v=a[i][j]-sum(l[i][k]*l[j][k] for k in range(j))
            if i==j:
                if not math.isfinite(v) or v<=0:raise ValueError('non-positive ridge system')
                l[i][j]=math.sqrt(v)
            else:l[i][j]=v/l[j][j]
    z=[]
    for i in range(n):z.append((b[i]-sum(l[i][j]*z[j] for j in range(i)))/l[i][i])
    x=[0.]*n
    for i in range(n-1,-1,-1):x[i]=(z[i]-sum(l[j][i]*x[j] for j in range(i+1,n)))/l[i][i]
    return x,{'solver':'dual_cholesky','iterations':None,'converged':True}


def cg(a,b,tolerance=1e-9,max_iterations=2000):
    n=len(b);x=[0.]*n;r=list(b);p=list(r);rr=sum(v*v for v in r);target=tolerance*max(1.,math.sqrt(rr))
    if math.sqrt(rr)<=target:return x,{'solver':'dual_cg','iterations':0,'converged':True}
    for iteration in range(1,max_iterations+1):
        ap=[sum(v*w for v,w in zip(row,p)) for row in a];den=sum(v*w for v,w in zip(p,ap))
        if den<=0:raise ValueError('CG curvature failure')
        step=rr/den;x=[v+step*w for v,w in zip(x,p)];r=[v-step*w for v,w in zip(r,ap)]
        new=sum(v*v for v in r)
        if math.sqrt(new)<=target:return x,{'solver':'dual_cg','iterations':iteration,'converged':True}
        p=[v+new/rr*w for v,w in zip(r,p)];rr=new
    return x,{'solver':'dual_cg','iterations':max_iterations,'converged':False}


class Regression:
    def __init__(self,mode,lam,kind='ridge',l1_ratio=0.):
        if lam<=0 or not 0<=l1_ratio<=1:raise ValueError('invalid regularization')
        self.mode,self.lam,self.kind,self.l1_ratio=mode,lam,kind,l1_ratio

    def fit(self,rows,features,meta,approval,solver='cholesky'):
        started=time.perf_counter();rows=checked_rows(rows,meta,approval)
        if not rows:raise ValueError('empty training data')
        if meta.get('policy',{}).get('split_kind')!='participant_food_group':raise ValueError('group protocol required')
        if meta.get('origin')=='external' and 'cross_sectional' not in approval.get('approved_modes',[]):raise ValueError('mode not approved')
        self.low,self.high=meta['rating_scale'];self.mean=sum(r['rating'] for r in rows)/len(rows)
        self.rep=Representation(self.mode).fit({r['item'] for r in rows},features)
        groups=defaultdict(list)
        for r in rows:groups[r['item']].append(r['rating'])
        items=sorted(groups);xs=[self.rep.vector(features[i]) for i in items]
        weights=[len(groups[i])/len(rows) for i in items];ys=[sum(groups[i])/len(groups[i]) for i in items]
        # Repeated identical food design rows can be aggregated exactly for squared loss.
        if self.kind=='ridge':self._ridge(xs,weights,ys,solver)
        elif self.kind=='elastic':self._elastic(xs,weights,ys)
        else:raise ValueError('unknown solver family')
        residual=[y-self.raw(x) for x,y in zip(xs,ys)]
        within=sum(sum((v-ys[j])**2 for v in groups[item]) for j,item in enumerate(items))/len(rows)
        loss=.5*(sum(w*r*r for w,r in zip(weights,residual))+within)
        l1=self.lam*self.l1_ratio;l2=self.lam*(1-self.l1_ratio)
        self.info.update(objective=loss+.5*l2*sum(v*v for v in self.coef.values())+l1*sum(abs(v) for v in self.coef.values()),
                         fit_seconds=time.perf_counter()-started,training_foods=len(items),features=len(self.coef),
                         nonzero=sum(abs(v)>1e-12 for v in self.coef.values()))
        return self

    def _ridge(self,xs,weights,ys,solver):
        mu=defaultdict(float)
        for x,w in zip(xs,weights):
            for t,v in x.items():mu[t]+=w*v
        mx=[dot(x,mu) for x in xs];mm=dot(mu,mu);sqrts=[math.sqrt(w) for w in weights];n=len(xs)
        a=[[0.]*n for _ in range(n)]
        for i in range(n):
            for j in range(i+1):
                value=(dot(xs[i],xs[j])-mx[i]-mx[j]+mm)*sqrts[i]*sqrts[j]+(self.lam if i==j else 0.)
                a[i][j]=a[j][i]=value
        b=[w*(y-self.mean) for w,y in zip(sqrts,ys)]
        alpha,self.info=cholesky(a,b) if solver=='cholesky' else cg(a,b)
        z=[v*w for v,w in zip(alpha,sqrts)];total=sum(z);self.coef={t:-total*v for t,v in sorted(mu.items())}
        for x,v in zip(xs,z):
            for t,w in x.items():self.coef[t]+=v*w
        self.intercept=self.mean-dot(mu,self.coef)
        grad={t:self.lam*v for t,v in self.coef.items()}
        residual=[self.raw(x)-y for x,y in zip(xs,ys)]
        for x,w,r in zip(xs,weights,residual):
            for t,v in x.items():grad[t]+=w*r*v
        kkt=max([abs(sum(w*r for w,r in zip(weights,residual)))]+[abs(g) for g in grad.values()])
        self.info.update(kkt_max=kkt,tolerance=1e-7,converged=self.info['converged'] and kkt<=1e-7)

    def _elastic(self,xs,weights,ys):
        postings=defaultdict(list)
        for i,x in enumerate(xs):
            for t,v in x.items():postings[t].append((i,v))
        self.coef={t:0. for t in sorted(postings)};self.intercept=self.mean;residual=[y-self.mean for y in ys]
        z={t:sum(weights[i]*v*v for i,v in ps) for t,ps in postings.items()}
        l1=self.lam*self.l1_ratio;l2=self.lam*(1-self.l1_ratio);converged=False;kkt=float('inf')
        for sweep in range(1,2001):
            shift=sum(w*r for w,r in zip(weights,residual));self.intercept+=shift;residual=[r-shift for r in residual]
            for t,old in self.coef.items():
                rho=sum(weights[i]*v*residual[i] for i,v in postings[t])+z[t]*old
                new=math.copysign(max(abs(rho)-l1,0.),rho)/(z[t]+l2)
                if new!=old:
                    for i,v in postings[t]:residual[i]-=(new-old)*v
                    self.coef[t]=new
            if sweep%10==0:
                checks=[abs(sum(w*r for w,r in zip(weights,residual)))]
                for t,v in self.coef.items():
                    g=-sum(weights[i]*x*residual[i] for i,x in postings[t])+l2*v
                    checks.append(abs(g+l1*math.copysign(1.,v)) if v else max(abs(g)-l1,0.))
                kkt=max(checks)
                if kkt<=1e-6:converged=True;break
        self.info={'solver':'coordinate_descent','iterations':sweep,'converged':converged,'kkt_max':kkt,'tolerance':1e-6}

    def raw(self,x):return self.intercept+dot(self.coef,x)

    def predict(self,features):
        x=self.rep.vector(features)
        return min(self.high,max(self.low,self.raw(x) if x else self.mean))

    def export(self):
        return {'representation':self.rep.export(),'coef':self.coef,'intercept':self.intercept,'mean':self.mean,
                'low':self.low,'high':self.high,'kind':self.kind,'lambda':self.lam,'l1_ratio':self.l1_ratio,'info':self.info}

    @classmethod
    def load(cls,data):
        obj=cls(data['representation']['mode'],data['lambda'],data['kind'],data['l1_ratio'])
        obj.rep=Representation.load(data['representation'])
        for k in ['coef','intercept','mean','low','high','info']:setattr(obj,k,data[k])
        return obj


def fit_residual_bias(rows,predictions,meta,approval,penalty=10.):
    rows=checked_rows(rows,meta,approval)
    users,items=defaultdict(list),defaultdict(list);bu=defaultdict(float);bi=defaultdict(float)
    for r,p in zip(rows,predictions,strict=True):
        value=(r['user'],r['item'],r['rating']-p);users[r['user']].append(value);items[r['item']].append(value)
    for step in range(1,201):
        change=0.
        for u,rs in users.items():
            value=sum(y-bi[i] for _,i,y in rs)/(penalty+len(rs));change=max(change,abs(value-bu[u]));bu[u]=value
        for i,rs in items.items():
            value=sum(y-bu[u] for u,_,y in rs)/(penalty+len(rs));change=max(change,abs(value-bi[i]));bi[i]=value
        if change<=1e-7:break
    return {'users':dict(bu),'items':dict(bi),'penalty':penalty,'iterations':step,'converged':change<=1e-7,'max_change':change}


def calibrated(base,query,support,features,rep,method,shrink):
    if not support:return base(query)
    if any(r['user']!=query['user'] or r['item']==query['item'] or r['event']==query['event'] for r in support):
        raise ValueError('support/query leakage')
    x=rep.vector(features[query['item']])
    if not x:return base(query)
    residual=[r['rating']-base(r) for r in support]
    if method=='offset':correction=sum(residual)/(len(support)+shrink)
    elif method=='similarity':
        sims=[dot(x,rep.vector(features[r['item']])) for r in support]
        correction=sum(s*r for s,r in zip(sims,residual))/(shrink+sum(s*s for s in sims))
    else:raise ValueError('unknown calibration')
    return min(100.,max(0.,base(query)+correction))
