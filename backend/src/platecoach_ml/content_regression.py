"""Experimental L2 content regression; training is guarded by ML-05 approvals."""
import math

from .core import checked_rows, content_tokens


class MeanPreference:
    """Statistical non-personalized mean/category-mean baselines; not advertised ML."""
    def __init__(self,by_category=False,shrinkage=10.):
        if shrinkage<=0:raise ValueError('positive shrinkage required')
        self.by_category,self.shrinkage=by_category,shrinkage

    def fit(self,rows,*,content,meta,approval=None):
        rows=checked_rows(rows,meta,approval)
        if not rows:raise ValueError('no labels')
        if self.by_category and meta.get('origin')=='external':
            mode='cross_sectional' if meta.get('policy',{}).get('split_kind')=='participant_food_group' else 'snapshot_limited'
            if mode not in (approval or {}).get('approved_modes',[]):
                raise ValueError('category content experiment not approved')
        self.content=content;self.mean=sum(r['rating'] for r in rows)/len(rows)
        self.categories={}
        for r in rows:
            category=content.get(r['item'],{}).get('category')
            if category:
                total,n=self.categories.get(category,(0.,0));self.categories[category]=(total+r['rating'],n+1)
        return self

    def score(self,user,item):
        total,n=self.categories.get(self.content.get(item,{}).get('category'),(0.,0))
        return (total+self.shrinkage*self.mean)/(n+self.shrinkage) if self.by_category else self.mean


class ContentRidge:
    """Batch gradient L2 regression on train-only normalized binary content."""
    def __init__(self, regularization=.01, steps=100, learning_rate=.5):
        if regularization<=0 or steps<1 or not 0<learning_rate<=.5:
            raise ValueError('invalid optimizer policy')
        self.reg,self.steps,self.rate=regularization,steps,learning_rate

    def vector(self,item):
        values=content_tokens(self.content.get(item,{}))&self.vocabulary
        norm=math.sqrt(len(values))
        return {t:1/norm for t in sorted(values)} if norm else {}

    def fit(self,rows,*,content,meta,approval=None):
        rows=checked_rows(rows,meta,approval)
        if not rows:raise ValueError('no labels')
        if meta.get('policy',{}).get('split_kind')!='participant_food_group':
            raise ValueError('this regressor requires declared cross-sectional group protocol')
        if meta.get('origin')=='external' and 'cross_sectional' not in (approval or {}).get('approved_modes',[]):
            raise ValueError('cross-sectional model experiment not approved')
        self.content=content
        self.vocabulary=set().union(*(content_tokens(content.get(r['item'],{})) for r in rows))
        self.weights={t:0. for t in sorted(self.vocabulary)}
        self.mean=sum(r['rating'] for r in rows)/len(rows)
        self.low,self.high=meta.get('rating_scale',(1,5))
        vectors={r['item']:self.vector(r['item']) for r in rows}
        for _ in range(self.steps):
            gradient={t:self.reg*w for t,w in self.weights.items()}
            for r in rows:
                x=vectors[r['item']]
                error=self.mean+sum(self.weights[t]*v for t,v in x.items())-r['rating']
                for t,v in x.items():gradient[t]+=error*v/len(rows)
            for t,g in gradient.items():self.weights[t]-=self.rate*g
        return self

    def raw_score(self,item):
        return self.mean+sum(self.weights[t]*v for t,v in self.vector(item).items())

    def score(self,user,item):
        return min(self.high,max(self.low,self.raw_score(item)))

    def score_with_feedback(self,item,support,regularization=1.):
        """Inference-only regularized residual correction; never changes weights."""
        if regularization<=0:raise ValueError('positive regularization required')
        q=self.vector(item);num=0.;den=regularization
        for row in support:
            if row['item']==item:raise ValueError('query rating leaked into support')
            if not math.isfinite(row['rating']) or not self.low<=row['rating']<=self.high:
                raise ValueError('invalid explicit support label')
            x=self.vector(row['item']);similarity=sum(v*x.get(t,0) for t,v in q.items())
            num+=similarity*(row['rating']-self.raw_score(row['item']));den+=similarity*similarity
        return min(self.high,max(self.low,self.raw_score(item)+num/den))
