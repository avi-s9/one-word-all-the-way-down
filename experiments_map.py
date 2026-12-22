import json, glob, numpy as np, torch
from huggingface_hub import hf_hub_download
from safetensors import safe_open
from transformers import AutoTokenizer
from sklearn.manifold import TSNE
z=np.load('map.npz'); w=[str(x) for x in z['w']]
tk=AutoTokenizer.from_pretrained('Qwen/Qwen2.5-1.5B'); f=hf_hub_download('Qwen/Qwen2.5-1.5B','model.safetensors')
with safe_open(f,'pt') as s: E=s.get_tensor('model.embed_tokens.weight').float()
for x in ('it','they','he','she','him','them','this','that','its','something'):
    e=tk.encode(' '+x)
    if x not in w and len(e)==1: w.append(x)
M=E[[tk.encode(' '+x)[0] for x in w]]; X=torch.nn.functional.normalize(M-M.mean(0),dim=1).numpy()
Y=TSNE(2,metric='cosine',perplexity=14,init='pca',random_state=3,early_exaggeration=16).fit_transform(X); Y=(Y-Y.mean(0))/np.abs(Y-Y.mean(0)).max()*1000
for t in ('trophy','it','coffee','king','doctor','money'):
    i=w.index(t); print(t,Y[i].round(),[w[j] for j in np.argsort(((Y-Y[i])**2).sum(1))[1:12]])
D=json.load(open('data.json')); D['words']=w; D['xy']=[int(v) for v in Y.round().flatten()]; D['vec']=[round(v,4) for v in E[37682].tolist()[:120]]
json.dump(D,open('data.json','w'),separators=(',',':')); a=D['att'][0]; print(a['L'],a['H'],'it row',a['a'][9])
