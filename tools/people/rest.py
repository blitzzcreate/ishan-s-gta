# puts a MakeHuman figure into the game's rest pose: 1.7575 m tall, straight, soles on y 0, facing +z, arms hanging with the palms to the thighs, its right side at +x; joints: ankle 0.085, knee 0.475, hip 0.90, neck 1.50, shoulder 1.395, elbow 1.122, wrist 0.868
import numpy as np
from mh import *
V0,VT,F,FT,G=base(); BODY=np.unique(F[G=='body']); BODY=BODY[BODY>=0]; BN,BW=weights(); IX={b:i for i,b in enumerate(BN)}; PAR={b:S['bones'][b]['parent'] for b in BN}
def unit(a): return a/np.linalg.norm(a)
def turn(a,b):      # the least rotation that takes direction a to b
    a,b=unit(a),unit(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def about(ax,t): ax=unit(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def under(b,top):
    while b:
        if b==top: return True
        b=PAR[b]
    return False
ARM={sd:np.array([under(b,'upperarm01.'+sd) for b in BN]) for sd in 'LR'}; LEG={sd:np.array([under(b,'upperleg01.'+sd) for b in BN]) for sd in 'LR'}
def order():
    out=[]; 
    def go(b):
        out.append(b); [go(k) for k in BN if PAR[k]==b]
    [go(b) for b in BN if PAR[b] is None]; return out
ORD=order()
RELAX={2:(4,-6,2),3:(8,-2,4),4:(11,0,5),5:(13,2,6)}; FAN={2:3.0,3:0.0,4:-2.0,5:-6.0}; GRIP={2:(66,92,56),3:(68,92,54),4:(70,92,52),5:(74,90,50)}
REF={}
def rest(P,grip=0.0,rots=None,ref=False):      # ref: a small change of the neutral figure, put into the pose with the very same turns, scale and joints
    b=P[BODY]; y0=b[:,1].min(); s=17.575/(b[:,1].max()-y0)/10
    if ref: y0,s=REF['ys']
    P=(P-[0,y0,0])*s; J=joints(P) if not ref else REF['J']
    if rots is None: REF.update(ys=(y0,s),J=J)
    H=lambda n:J[S['bones'][n]['head']]; T={}; R={}; keep={} if rots is None else rots
    def rot(n,f):
        if rots is None: keep[n]=f()
        return keep[n]
    for n in ORD:
        p=PAR[n]; A=R.get(p,np.eye(3)); t=T.get(p,np.zeros(3)); r=np.eye(3); sd=n[-1]; sg=1 if sd=='L' else -1
        if n[:-1]=='upperarm01.': r=rot(n,lambda: turn(H('lowerarm01.'+sd)-H(n),np.array([sg*0.080,-1,0.012])))
        elif n[:-1]=='lowerarm01.': r=rot(n,lambda: A.T@turn(A@(H('wrist.'+sd)-H(n)),np.array([sg*0.024,-1,0.045]))@A)
        elif n[:-1]=='wrist.':
            def f():
                M=A; q=M@(H('finger5-1.'+sd)-H('finger2-1.'+sd)); a=np.arctan2(q[0],-q[2]); X=about(np.array([0,1.0,0]),a) ; d=X@M@(H('finger3-1.'+sd)-H(n)); X=turn(d,np.array([-sg*0.02,-1,0.05]))@X; return M.T@X@M
            r=rot(n,f)
        elif n.startswith('finger') and n[6]!='1':
            k=int(n[6]); j=int(n[8])-1; 
            def f(k=k,j=j,n=n):      # bent about the line of the knuckles; at the knuckle also brought beside the middle finger
                M=A; ac=M@(H('finger5-1.'+sd)-H('finger2-1.'+sd)); own=unit(M@(H('finger%d-3.'%k+sd)-H('finger%d-1.'%k+sd))); ac=unit(ac-own*(ac@own)); a=np.radians((1-grip)*RELAX[k][j]+grip*GRIP[k][j]); B=about(ac,a*sg)
                if j==0:
                    d3=M@(H('finger3-2.'+sd)-H('finger3-1.'+sd)); nn=unit(np.cross(ac,d3)); dk=M@(H('finger%d-2.'%k+sd)-H(n)); fl=lambda q:unit(q-nn*(q@nn)); u,v=fl(d3),fl(dk); an=np.arctan2(np.cross(v,u)@nn,u@v); B=B@about(nn,an-np.radians(FAN[k])*sg)
                return M.T@B@M
            r=f() if rots is None or grip else keep.get(n,np.eye(3)); keep[n]=r if not grip else keep.get(n,r)
        elif n.startswith('finger1'):
            j=int(n[8])-1
            def f(j=j,n=n):      # the thumb lies beside the hand, and closes over the fingers
                M=A; part=lambda R_,w:(lambda t:about(np.array([R_[2,1]-R_[1,2],R_[0,2]-R_[2,0],R_[1,0]-R_[0,1]]),t*w))(np.arccos(np.clip((np.trace(R_)-1)/2,-1,1)))
                if j==0: d=M@(H('finger1-3.'+sd)-H(n)); a0=part(turn(d,np.array([-sg*0.30,-0.84,0.46])),0.80); a1=part(turn(d,np.array([-sg*0.62,-0.74,0.26])),0.85); B=a0 if grip==0 else part(a1@a0.T,grip)@a0
                else: d=M@(H('finger1-3.'+sd)-H('finger1-2.'+sd)); ax=np.cross(unit(d),unit(np.array([-sg*0.10,-0.25,-0.96]))); B=about(np.array([0,-0.5,-0.85]),np.radians((0,6,10)[j]*(1-grip))*sg)@about(ax,np.radians((0,30,52)[j]*grip))
                return M.T@B@M
            r=f() if rots is None or grip else keep.get(n,np.eye(3)); keep[n]=r if not grip else keep.get(n,r)
        elif n[:-1]=='upperleg01.': r=rot(n,lambda: turn(H('lowerleg01.'+sd)-H(n),np.array([sg*0.100-H(n)[0],-(H(n)[1]-H('lowerleg01.'+sd)[1]),0.012-H(n)[2]+H('spine05')[2]*0])))
        elif n[:-1]=='lowerleg01.': r=rot(n,lambda: A.T@turn(A@(H('foot.'+sd)-H(n)),np.array([-sg*0.006,-1,-0.045]))@A)
        elif n[:-1]=='foot.': r=rot(n,lambda: A.T@about(np.array([0,1.0,0]),-sg*np.radians(4)))
        h=H(n); R[n]=A@r; T[n]=t+A@(h-r@h)
    rest.R={n:R[n].copy() for n in BN}
    M=np.stack([R[n] for n in BN]); t=np.stack([T[n] for n in BN]); Q=np.einsum('vb,bij,vj->vi',BW,M,P)+BW@t; no=BW.sum(1)<1e-6; Q[no]=P[no]
    j={n:R[n]@H(n)+T[n] for n in BN}
    # heights of the joints to those of the game, for the legs and trunk and for the arms by themselves
    ky=lambda n:(j[n+'.L'][1]+j[n+'.R'][1])/2; lo=Q[BODY][:,1].min(); src=[lo,ky('foot'),ky('lowerleg01'),ky('upperleg01'),j['neck01'][1],P[BODY][:,1].max()]; dst=[0,0.085,0.475,0.90,1.497,1.7575]; w=(BW@ARM['L'].astype(float))+(BW@ARM['R'].astype(float))
    
    if ref: src=REF['src']
    elif rots is None: REF['src']=src
    yb=np.interp(Q[:,1],src,dst); yb=np.where(Q[:,1]>src[-1],Q[:,1]-src[-1]+dst[-1],yb); sa=[ky('wrist')-0.3,ky('wrist'),ky('lowerarm01'),ky('upperarm01'),ky('upperarm01')+0.2]; da=[0.868-0.3,0.868,1.122,1.395,1.395+0.2]; ya=np.interp(Q[:,1],sa,da); Q[:,1]=(1-w)*yb+w*ya
    Q[:,2]-=0.016; Q[:,0]*=-1; jj={}
    for n in BN: q=j[n].copy(); a=1.0 if (ARM['L']|ARM['R'])[IX[n]] else 0.0; q[1]=np.interp(q[1],sa,da) if a else np.interp(q[1],src,dst); q[2]-=0.016; q[0]*=-1; jj[n]=q
    return Q,jj,keep
def human(g=0.5,race=(1/3,1/3,1/3),age='young',m='averagemuscle',w='averageweight'):
    P=V0.copy()
    for gn,gw in (('female',g),('male',1-g)):
        P+=gw*target(f'macrodetails/universal-{gn}-{age}-{m}-{w}')
        for r,rw in zip(('african','asian','caucasian'),race): P+=gw*rw*target(f'macrodetails/{r}-{gn}-{age}')
    return P
