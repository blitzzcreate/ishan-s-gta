from pack import *
big={r:v for r,v in names.items()}; kind={}
for r,v in big.items(): kind[r]='body' if v[0]>3500 else 'head' if v[0]>3000 else 'hand' if v[0]==1598 else 'foot' if v[0]==1072 else 'mouth' if v[0]==398 else 'socket'
kf=np.array([kind[r] for r in isl]); use=np.isin(kf,['body','head','hand','foot'])
for k,rings in (('socket',2),('mouth',2)):      # of the inside of the eyelids and lips only the first rows, so that they have a thickness
    edge=np.unique(fq[kf=='head']); near=np.isin(np.arange(nv),edge); sel=np.zeros(len(fq),bool)
    for _ in range(rings): hit=(kf==k)&near[fq].any(1); sel|=hit; near[np.unique(fq[hit])]=True
    use|=sel; print(k,'kept',sel.sum())
q=fq[use]; t=ft[use]; k=kf[use]; pairs=np.stack([q.ravel(),t.ravel()],1); up,inv=np.unique(pairs,axis=0,return_inverse=True); Q=inv.reshape(-1,4); rv=up[:,0]; ruv=VT[up[:,1]]; print('faces',len(Q),'drawn vertices',len(rv))
c=D0[q].mean(1); lm=limb[q]; w0=w[q][:,:,0].mean(1); lim=np.array([np.bincount(a,minlength=5).argmax() for a in lm]); PART=['head','neck','trunk','armR','armL','handR','handL','legR','legL','footR','footL','lids','lips']
P_=np.full(len(q),2); P_[k=='head']=0; P_[(k=='head')&(c[:,1]<1.50)]=1; P_[k=='socket']=11; P_[k=='mouth']=12
r=c[:,0]>0; P_[(k=='body')&np.isin(lim,[3,4])&(w0>0.35)]=0; m=(k=='body')&np.isin(lim,[3,4])&(w0>0.35); P_[m]=np.where(r[m],3,4); m=(k=='body')&np.isin(lim,[1,2])&(w0>0.45); P_[m]=np.where(r[m],7,8); m=k=='hand'; P_[m]=np.where(r[m],5,6); m=k=='foot'; P_[m]=np.where(r[m],9,10); m=(k=='body')&(c[:,1]>1.455)&(P_==2); P_[m]=1
print({PART[i]:int((P_==i).sum()) for i in range(len(PART))})
# ---- the surface sampled for clothes: rays from the middle outward -> which triangle, and where on it
tri=np.concatenate([fq[:,[0,1,2]],fq[:,[0,2,3]]]); tk=np.concatenate([kf,kf]); tl=np.concatenate([np.array([np.bincount(a,minlength=5).argmax() for a in limb[fq]])]*2); tw=np.concatenate([w[fq][:,:,0].mean(1)]*2)
def cast(O,Dv,sel,far=True):      # -> triangle (or -1), b1, b2
    T_=np.where(sel)[0]; a,b,c_=D0[tri[T_,0]],D0[tri[T_,1]],D0[tri[T_,2]]; e1,e2=b-a,c_-a; out=np.full((len(O),3),-1.0); 
    for i0 in range(0,len(O),256):
        o=O[i0:i0+256][:,None]; d=Dv[i0:i0+256][:,None]; p=np.cross(d,e2[None]); det=(p*e1[None]).sum(-1); det=np.where(abs(det)<1e-12,1e-12,det); s=o-a[None]; u=(s*p).sum(-1)/det; qv=np.cross(s,e1[None]); v=(d*qv).sum(-1)/det; tt=(e2[None]*qv).sum(-1)/det; ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(tt>1e-4); tt=np.where(ok,tt,-1 if far else 9); j=tt.argmax(1) if far else tt.argmin(1); r_=np.arange(len(j)); good=ok[r_,j]; out[i0:i0+256][good]=np.stack([T_[j],u[r_,j],v[r_,j]],1)[good]
    return out
def ringO(cx,cy,cz,n): a=np.arange(n)/n*2*np.pi; return np.tile([cx,cy,cz],(n,1)).astype(float),np.stack([np.cos(a),0*a,np.sin(a)],1)
SURF={}
def table(name,ys,center,n,sel):
    R_=[]
    for yy in ys: o,d=ringO(*center(yy),n); R_.append(cast(o,d,sel))
    SURF[name]=dict(y=[float(ys[0]),float(ys[-1]),len(ys)],n=n,hit=np.array(R_)); print(name,'missing',int((SURF[name]['hit'][:,:,0]<0).sum()),'of',len(ys)*n)
body=tk=='body'; hd=np.isin(tk,['head']); jn=lambda n:JN[n]; mid=lambda y0,p0,y1,p1,yy:p0+(p1-p0)*np.clip((yy-y0)/(y1-y0),0,1)
trunkF=(body|hd)&~(np.isin(tl,[3,4])&(tw>0.75)); table('torso',np.linspace(0.86,1.50,65),lambda yy:(0,yy,-0.010),48,trunkF)
for sd,s1 in (('R',1),('L',-1)):
    H_,K_,A_=jn('upperleg01.'+sd),jn('lowerleg01.'+sd),jn('foot.'+sd); lg=lambda yy:(lambda p:(p[0],yy,p[2]))(mid(.475,K_,.90,H_,yy) if yy>.475 else mid(.085,A_,.475,K_,yy)); side=D0[tri].mean(1)[:,0]*s1>0
    table('leg'+sd,np.linspace(0.05,0.93,56),lg,28,(body|(tk=='foot'))&side&~np.isin(tl,[3,4]))
    S_,E__,W_=jn('upperarm01.'+sd),jn('lowerarm01.'+sd),jn('wrist.'+sd); ag=lambda yy:(lambda p:(p[0],yy,p[2]))(mid(1.122,E__,1.395,S_,yy) if yy>1.122 else mid(.868,W_,1.122,E__,yy)); la=3 if sd=='R' else 4
    table('arm'+sd,np.linspace(0.86,1.42,44),ag,24,((body&(tl==la)&(tw>0.02))|((tk=='hand')&side)))
# the head: from its middle, straight out at every height; the plain one leaves out nose, eyes, lips and ears, whose places are filled from beside them
table('head',np.linspace(-0.125,0.137,56)+1.62,lambda yy:(0,yy,0.030 if yy<1.70 else 0.030-(yy-1.70)*0.2),48,hd)
