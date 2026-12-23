# reads the MakeHuman base mesh, its skeleton and weights, and its shape targets (all CC0) into arrays
import numpy as np, json, os
MHDIR=os.path.join(os.environ.get('MAKEHUMAN','makehuman'),''); OUT='../../src/data/'      # what README.md says to put there, and where the results go
def base():
    V=[];T=[];F=[];FT=[];G=[];g=''
    for l in open(MHDIR+'base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt'): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '):
            q=[x.split('/') for x in l.split()[1:]]; F.append([int(x[0])-1 for x in q]+([-1] if len(q)==3 else [])); FT.append([int(x[1])-1 for x in q]+([-1] if len(q)==3 else [])); G.append(g)
    return np.array(V),np.array(T),np.array(F),np.array(FT),np.array(G)
Z=np.load(MHDIR+'targets.npz',allow_pickle=False)
def target(name,n=19158):      # in decimeters, as the mesh
    a=np.zeros((n,3)); i=Z['targets/'+name+'.index']; v=Z['targets/'+name+'.vector']
    if len(i): a[i]=v*1e-3
    return a
S=json.load(open(MHDIR+'default.mhskel')); W=json.load(open(MHDIR+'default_weights.mhw'))['weights']
def joints(V): return {k:V[v].mean(0) for k,v in S['joints'].items()}
def weights(n=19158):
    B=list(S['bones']); M=np.zeros((n,len(B)))
    for i,b in enumerate(B):
        for vi,w in W.get(b,[]): M[vi,i]=w
    s=M.sum(1,keepdims=True); s[s==0]=1; return B,M/s
