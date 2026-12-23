# makes human.bin: the body mesh in the game's rest pose, how it hangs on the joints, the axes it can be changed along, and its surface sampled for clothes
import json, struct, zlib, sys, time
from rest import *; from axes import *
import numpy as np
t0=time.time(); neutral=human(); N,JN,ROT=rest(neutral); nv=len(N)
# ---- which vertices are kept: the skin, the two helpers that clothes are cut from, the eyes and lashes, and the little cubes that tell where joints are
grp=lambda *g:np.unique(F[np.isin(G,g)][F[np.isin(G,g)]>=0]); jl={k:v for k,v in S['joints'].items()}; jv=np.unique(np.concatenate([np.array(v) for v in jl.values()]))
HELP=['helper-tights','helper-skirt','helper-l-eye','helper-r-eye','helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2']; keep=np.unique(np.concatenate([grp('body',*HELP),jv])); new=-np.ones(nv,int); new[keep]=np.arange(len(keep)); print('vertices',len(keep))
# ---- a tailor's dummy where clothes always are: the chest and the seat are smoothed over (a linear step, the same for the shape and for every change of it)
from scipy.sparse import coo_matrix, diags
bq=F[G=='body']; e=np.concatenate([bq[:,[0,1]],bq[:,[1,2]],bq[:,[2,3]],bq[:,[3,0]]]); e=np.concatenate([e,e[:,::-1]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(nv,nv)).tocsr(); A.data[:]=1; dg=np.asarray(A.sum(1)).ravel(); dg[dg==0]=1; AV=diags(1/dg)@A
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1)); x,y,z=N.T; aw=(BW@(ARM['L']|ARM['R']).astype(float))
m2=sm(0.76,0.80,y)*sm(0.99,0.94,y)*sm(0.105,0.07,abs(x)); isb=np.zeros(nv,bool); isb[BODY]=True; m2*=isb
# the middle of each side of the chest is not taken from the body at all: it is filled in from the ring round it, as smoothly as a thin sheet would lie there (one matrix, so that every change of the shape gets the same)
from scipy.sparse.linalg import splu
def sheet():
    tr=np.concatenate([bq[:,[0,1,2]],bq[:,[0,2,3]]]); el=np.zeros(nv); ct=np.zeros(nv)
    for i,j in ((0,1),(1,2),(2,3),(3,0)): d=np.linalg.norm(N[bq[:,i]]-N[bq[:,j]],axis=1); np.add.at(el,bq[:,i],d); np.add.at(ct,bq[:,i],1)
    el/=np.maximum(ct,1); reg=isb&(y>1.12)&(y<1.40)&(z>0.03)&(aw<0.25)&(abs(x)>0.03); hole=np.zeros(nv,bool)
    for sg in (1,-1):
        c=np.where(reg&(x*sg>0))[0]; c=c[np.argsort(el[c])[:24]]; mid=np.median(N[c],0); d=np.linalg.norm((N-mid)*[1,1,0.6],axis=1); hole|=reg&(x*sg>0)&(d<0.052); print('chest',np.round(mid,3),'edges there',round(float(el[c].mean())*1000,1),'mm of',round(float(el[reg].mean())*1000,1),'points',int((reg&(x*sg>0)&(d<0.052)).sum()))
    I=[];J_=[];Vv=[]
    for a,b,c in ((0,1,2),(1,2,0),(2,0,1)):      # cotangent weights: smooth in centimeters, not in faces
        u=N[tr[:,a]]-N[tr[:,c]]; v=N[tr[:,b]]-N[tr[:,c]]; w_=np.clip((u*v).sum(1)/np.maximum(np.linalg.norm(np.cross(u,v),axis=1),1e-9),-3,8)/2; I+=[tr[:,a],tr[:,b]]; J_+=[tr[:,b],tr[:,a]]; Vv+=[w_,w_]
    Wm=coo_matrix((np.concatenate(Vv),(np.concatenate(I),np.concatenate(J_))),shape=(nv,nv)).tocsr(); ar=np.zeros(nv); aa=np.linalg.norm(np.cross(N[tr[:,1]]-N[tr[:,0]],N[tr[:,2]]-N[tr[:,0]]),axis=1)/6
    for k in range(3): np.add.at(ar,tr[:,k],aa)
    L=diags(1/np.maximum(ar,1e-9))@(Wm-diags(np.asarray(Wm.sum(1)).ravel())); near=hole.copy(); near|=(np.asarray(A@hole.astype(float)).ravel()>0)&isb; L=(diags(np.sqrt(np.maximum(ar,1e-9)))@L).tocsr()[np.where(near)[0]].tocsc(); h=np.where(hole)[0]; f=np.where(isb&~hole)[0]; Lh=L[:,h]; Lf=L[:,f]; use=np.where(np.asarray(abs(Lf).sum(0)).ravel()>0)[0]; Lf=Lf[:,use]
    return h,f[use],-splu((Lh.T@Lh).tocsc()).solve((Lh.T@Lf).toarray())
CH,CF,CM=sheet()
def dummy(P):
    Q=P.copy(); Q[CH]=CM@Q[CF]
    for m,k in ((m2,40),):
        R_=Q.copy()
        for _ in range(k): R_=np.where(isb[:,None],AV@R_,R_)
        Q=Q+m[:,None]*(R_-Q)
    return Q
D0=dummy(N)
# ---- how it hangs on the joints: limb 0 trunk, 1 right leg, 2 left, 3 right arm, 4 left, and three weights, as 49_avatar.js has them
col=lambda *tops:BW@np.array([any(under(b,t) for t in tops) for b in BN]).astype(float)
limb=np.zeros(nv,int); w=np.zeros((nv,3)); w[:,0]=sm(0.92,1.10,D0[:,1]); nk=sum(k*(BW[:,IX[b]]) for b,k in (('neck01',.30),('neck02',.55),('neck03',.80)))+col('head'); w[:,1]=np.clip(nk,0,1)
nape=np.clip(nk,0,1).copy()      # (how far the neck takes a point along that hangs on an arm as well: what lies between neck and shoulder goes with both)
for sd,la,ll in (('R',3,1),('L',4,2)):
    a=col('upperarm01.'+sd); l=col('upperleg01.'+sd); q=a>0.004; limb[q]=la; w[q]=np.stack([a,col('lowerarm01.'+sd),col('wrist.'+sd)],1)[q]; q=(l>0.004)&(a<=0.004)&((D0[:,0]>0) if sd=='R' else (D0[:,0]<=0)); limb[q]=ll; w[q]=np.stack([l,col('lowerleg01.'+sd),col('foot.'+sd)],1)[q]
# (the helpers have no weights of their own: those of the nearest skin)
from scipy.spatial import cKDTree
nob=np.setdiff1d(keep,BODY); d,i=cKDTree(D0[BODY]).query(D0[nob],k=4); wt=1/(d+1e-3); wt/=wt.sum(1,keepdims=True); nn=BODY[i]; nape[nob]=(nape[nn]*wt).sum(1); limb[nob]=limb[nn[:,0]]; same=(limb[nn]==limb[nn[:,:1]])*wt; same/=same.sum(1,keepdims=True); w[nob]=(w[nn]*same[:,:,None]).sum(1)
# ---- faces of the skin, with their place on the pictures; the inside of the mouth is left out
fb=np.where(G=='body')[0]; fq=F[fb]; ft=FT[fb]; uv=VT[ft].mean(1); D=D0
par=np.arange(len(VT)); 
def find(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for q in ft:
    r=find(q[0])
    for k in q[1:]: par[find(k)]=r
isl=np.array([find(q[0]) for q in ft]); names={}
for r in np.unique(isl): s=isl==r; names[r]=(int(s.sum()),np.round(uv[s].min(0),2),np.round(uv[s].max(0),2),np.round(D[fq[s]].mean((0,1)),2))
if __name__=='__main__':
    for r,v in sorted(names.items(),key=lambda t:-t[1][0]): print(v)
    print(round(time.time()-t0,1),'s')
