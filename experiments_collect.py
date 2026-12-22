import torch, json, re, numpy as np
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(2); torch.manual_seed(0)
n='Qwen/Qwen2.5-1.5B'; tk=AutoTokenizer.from_pretrained(n); m=AutoModelForCausalLM.from_pretrained(n,dtype=torch.bfloat16,attn_implementation='eager').eval()
S="The trophy didn't fit in the suitcase because it was too"; O={'s':S}
dec=lambda i: tk.decode([i])
def toks(s): return [[dec(i),i] for i in tk.encode(s)]
O['tok']={'English':toks(S+' big.'),'Spanish':toks('El trofeo no cabía en la maleta porque era demasiado grande.'),'Hindi':toks('ट्रॉफी सूटकेस में नहीं आई क्योंकि वह बहुत बड़ी थी।'),'strawberry':toks('How many r’s are in strawberry?')}
for k,v in O['tok'].items(): print(k,len(v),v)
ids=tk(S,return_tensors='pt')
with torch.no_grad(): o=m(**ids,output_attentions=True,output_hidden_states=True)
A=torch.stack([a[0].float() for a in o.attentions]); N=A.shape[-1]
prev=torch.stack([A[:,:,i,i-1] for i in range(2,N)]).mean(0); first=A[:,:,2:,0].mean(-1)
print('prev-word heads',[(int(x)//12,int(x)%12,round(prev.flatten()[x].item(),2)) for x in prev.flatten().topk(4).indices]); print('mean on first word',round(A[:,:,2:,0].mean().item(),2),'heads >.8',int((first>.8).sum()))
sel=[(21,7),(int(prev.argmax())//12,int(prev.argmax())%12),(9,3),(int(first.argmax())//12,int(first.argmax())%12)]
O['att']=[dict(L=l+1,H=h+1,a=[[round(x,3) for x in r] for r in A[l,h].tolist()]) for l,h in sel]
for l,h in sel: print(l,h,[round(x,2) for x in A[l,h,-1].tolist()])
lay=[]
for L in range(1,29):
    x=o.hidden_states[L][0,-1]; x=x if L==28 else m.model.norm(x); p=m.lm_head(x).float().softmax(-1).topk(3); lay.append([[dec(i),round(v,3)] for v,i in zip(p.values.tolist(),p.indices.tolist())])
O['lay']=lay
lg=o.logits[0,-1].float(); t=lg.topk(400); O['odds']=[[dec(i),round(v,3)] for v,i in zip(t.values.tolist(),t.indices.tolist())][:60]; O['lse']=round(torch.logsumexp(lg,0).item(),4)
for T in (.5,1,1.5,2): print('T',T,'top60 share',round(((t.values[:60]/T).logsumexp(0)-(lg/T).logsumexp(0)).exp().item(),3))
for p in (S+' big, so',S+' big. So',S+' big, so we'):
    q=tk(p,return_tensors='pt'); g=m.generate(**q,max_new_tokens=16,do_sample=False)[0,q.input_ids.shape[1]:]; print(repr(p[-12:]),repr(tk.decode(g))); O.setdefault('go',{})[p[len(S):]]=[dec(i) for i in g.tolist()]
W=m.model.layers[21].self_attn.q_proj.weight.float(); print('q_proj',W.shape); r=slice(7*128,7*128+40); O['w']=[[round(x,4) for x in row] for row in W[r,:60].tolist()]
i=ids.input_ids[0,1].item(); O['vec']=[round(x,4) for x in m.model.embed_tokens.weight[i].float().tolist()][:400]
# word map
from wordfreq import top_n_list
stop=set("the and for that you with this was are have not but from they his what all your can has one will just about out like who when more their there her would she been were which had how them some than then its also our did any into him could because other these those where should here being through after before does such each very too most own same while both few down off over under again once only even still why yes she's".split())
ws=[]
for w in top_n_list('en',9000):
    if re.fullmatch('[a-z]{3,11}',w) and w not in stop:
        e=tk.encode(' '+w)
        if len(e)==1: ws.append((w,e[0]))
    if len(ws)>=2600: break
extra=['trophy','suitcase','medal','luggage','prize','award']; have={w for w,_ in ws}
for w in extra:
    e=tk.encode(' '+w)
    if w not in have and len(e)==1: ws.append((w,e[0]))
E=m.model.embed_tokens.weight[[i for _,i in ws]].float(); X=torch.nn.functional.normalize(E-E.mean(0),dim=1)
nm=[w for w,_ in ws]
for w in ('trophy','suitcase','king','coffee','monday','doctor','money'):
    if w in nm: s=X@X[nm.index(w)]; print(w,[(nm[j],round(s[j].item(),2)) for j in s.topk(9).indices.tolist()][1:])
np.savez('map.npz',X=X.detach().numpy(),w=np.array(nm)); json.dump(O,open('collect.json','w'),ensure_ascii=False)
# deletion
P=[S,"The capital of France is","Two plus two equals","Water freezes at"]
gen=lambda p: tk.decode(m.generate(**(q:=tk(p,return_tensors='pt')),max_new_tokens=14,do_sample=False)[0,q.input_ids.shape[1]:])
G=[p for k,p in m.named_parameters() if p.dim()==2 and 'embed' not in k]; tot=sum(p.numel() for p in G); D=[]; print('deletable',tot)
last=0
for f in (0,.001,.01,.05,.1,.15,.2,.25,.3,.4,.5):
    q=(f-last)/(1-last); last=f; torch.manual_seed(int(f*1000)+5)
    if q>0:
        for p in G:
            for c in p.data.split(256): c.masked_fill_(torch.rand(c.shape)<q,0)
    with torch.no_grad(): pr=m(**ids).logits[0,-1].float().softmax(-1)
    t=pr.topk(4); D.append(dict(f=f,big=round(pr[tk.encode(' big')[0]].item(),3),top=[[dec(i),round(v,3)] for v,i in zip(t.values.tolist(),t.indices.tolist())],out=[gen(p) for p in P])); print(f,D[-1]['big'],D[-1]['top'][:3],D[-1]['out'],flush=True)
O['del']=D; O['delP']=P; O['delN']=tot; json.dump(O,open('collect.json','w'),ensure_ascii=False)
