import json, numpy as np
from sklearn.manifold import TSNE
O=json.load(open('collect.json')); z=np.load('map.npz'); X,w=z['X'],[str(x) for x in z['w']]
Y=TSNE(2,metric='cosine',perplexity=14,init='pca',random_state=3,early_exaggeration=16).fit_transform(X); Y=(Y-Y.mean(0))/np.abs(Y-Y.mean(0)).max()*1000
for t in ('trophy','coffee','king','doctor','money'):
    i=w.index(t); print(t,[w[j] for j in np.argsort(((Y-Y[i])**2).sum(1))[1:12]])
D=dict(tok=O['tok'],att=O['att'],lay=O['lay'],odds=O['odds'],lse=O['lse'],w=[r[:14] for r in O['w']],go=O['go'][' big, so we'],dl=[dict(f=d['f'],big=d['big'],out=d['out']) for d in O['del']],P=O['delP'],n=O['delN'],words=w,xy=[int(v) for v in Y.round().flatten()])
for d in D['dl']: d['out']=[o.replace('<|endoftext|>','').replace('\ufffd','·') for o in d['out']]
json.dump(D,open('data.json','w'),ensure_ascii=True,separators=(',',':')); import os; print(os.path.getsize('data.json')//1024,'KB'); print(O['lay'][8:28]); print(O['go'])
