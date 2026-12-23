# the last of the three: the axes, the moves and the fingers, and everything written to human.bin
exec(open('pack2.py').read())
SC=16384.0; out=[]; blob=bytearray(); head={'scale':SC,'parts':PART,'arrays':{},'axes':{},'poses':{}}
def put(name,a,kind,delta=False):      # kind u8 u16 i16; two-byte numbers go in as their low bytes and then their high ones, which packs better
    a=np.asarray(a).ravel().astype(np.int64); 
    if delta: a=np.diff(a,prepend=0)
    if kind=='u8': b=a.astype(np.uint8).tobytes()
    else: c=(a&0xffff).astype(np.uint16); b=(c&255).astype(np.uint8).tobytes()+(c>>8).astype(np.uint8).tobytes()
    head['arrays'][name]=[kind+('d' if delta else ''),len(a),len(blob)]; blob.extend(b)
q16=lambda a:np.clip(np.round(a*SC),-32768,32767)
K=keep; P0=D0[K]; put('pos',q16(P0).T,'i16'); put('limb',limb[K],'u8'); put('w',(w[K]*255).round().T,'u8'); put('nape',(np.where(limb>2,nape,0)[K]*255).round(),'u8')
put('rv',new[rv],'u16',True); fk=np.empty(len(rv),object); fk[Q.ravel()]=np.repeat(k,4); u_,v_=ruv.T; pic=np.isin(fk,['body','hand','foot']).astype(int)      # where each drawn vertex lies on its picture (0: the head, 1: the body), measured from the lower left corner
nu=np.where(pic==0,(v_-.14)/.68,np.where(fk=='body',u_/.76*512/1024,np.where(fk=='hand',(u_-.355)/.41*840/1024,(520+(u_-.015)/.36*500)/1024))); nvv=np.where(pic==0,1-(u_-.64)/.36,np.where(fk=='body',1-(1-v_)/.86*580/1024,np.where(fk=='hand',1-(600+((1-v_)-.80)/.20*410)/1024,1-((1-v_)-.825)/.175*243/1024)))
put('uv',np.round(np.clip(np.stack([nu,nvv]),0,1)*65535),'u16'); put('pic',pic,'u8'); o=np.argsort(P_,kind='stable'); put('quads',Q[o].ravel(),'u16',True); put('part',P_[o],'u8')
for h in ('tights','skirt'): f=F[G=='helper-'+h]; put(h,new[f].ravel(),'u16',True)
for sd in 'lr':
    for n in '12': f=np.where(G==f'helper-{sd}-eyelashes-{n}')[0]; vv,iv=np.unique(np.stack([F[f].ravel(),FT[f].ravel()],1),axis=0,return_inverse=True); nm='lash'+('L' if sd=='l' else 'R')+n; put(nm+'v',new[vv[:,0]],'u16'); put(nm+'uv',np.round(VT[vv[:,1]]*65535).T,'u16'); put(nm+'q',iv.reshape(-1),'u16')
    e=np.unique(F[G==f'helper-{sd}-eye']); put('eye'+('L' if sd=='l' else 'R'),new[e],'u16')
J_=['head____head','head____tail','jaw____head','jaw____tail','neck01____head','neck02____head','neck03____head']+[k for k in jl if any(k.startswith(p) for p in ('eye.','oris','levator','orbicularis','oculi','temporalis','risorius','special','clavicle','wrist','finger','metacarpal','upperarm01','lowerarm01','foot','toe1-1')) and '__' in k and 'plane' not in k]
idx=[];cnt=[]
for k in J_: idx+=list(new[np.array(jl[k])]); cnt.append(len(jl[k]))
head['points']=[k.replace('____','.') for k in J_]; put('pointN',cnt,'u8'); put('pointV',idx,'u16')
for n,s in SURF.items():
    h=s['hit'].reshape(-1,3); ok=h[:,0]>=0; ti=np.where(ok,h[:,0],0).astype(int); tv=new[tri[ti]]; tv[~ok]=65535; put('s_'+n+'_v',tv.T,'u16'); put('s_'+n+'_b',np.round(np.where(ok[:,None],h[:,1:],0)*255).T,'u8'); head['arrays']['s_'+n]=[s['y'],s['n']]
# ---- the axes
def axis(name,side,P,ref):
    R_,_,_=rest(P,0,ROT,ref); d=(dummy(R_)-D0)[K]; d[~np.isfinite(d)]=0; big=abs(d).max(1)>(0.00006 if ref else 0.00012); ii=np.where(big)[0]; key=name+side; put('a_'+key+'_i',ii,'u16',True); put('a_'+key+'_d',q16(d[ii]).T,'i16'); head['axes'].setdefault(name,{})[side]=[len(ii),round(float(abs(d).max()),4)]
def total(l,k=1.0):
    a=neutral.copy()
    for t_,x_ in l: a=a+k*x_*target(t_)
    return a
for D_ in (FACE,BODY_):
    for n,(a,b_) in D_.items():
        axis(n,'+',total(a),True)
        if b_: axis(n,'-',total(b_),True)
H2=lambda **k:sum(human(g,**k) for g in (0,1))/2; third=(1/3,)*3
axis('frame','+',human(1),False); axis('frame','-',human(0),False); axis('age','+',H2(age='old'),False)
for n,r_ in (('faceA',(1,0,0)),('faceB',(0,1,0)),('faceC',(0,0,1))): axis(n,'+',H2(race=r_),False)
axis('weight','+',H2(w='maxweight'),False); axis('weight','-',H2(w='minweight'),False); axis('muscle','+',H2(m='maxmuscle'),False); axis('muscle','-',H2(m='minmuscle'),False)
br='breast/female-young-averagemuscle-averageweight-%s-averagefirmness'; axis('chest','+',neutral+target(br%'maxcup')*0.6,False); axis('chest','-',neutral+target(br%'mincup')*0.8,False)
# ---- what moves while it is worn: a shift for every vertex, and which number of the pose brings it on
mv=np.zeros((nv,3)); mi=np.zeros(nv,int); Gp,_,_=rest(neutral,1.0,ROT); 
for n,l in POSES.items():
    d=dummy(rest(total(l),0,ROT,True)[0])-D0; ii=np.where(abs(d[K]).max(1)>0.00006)[0]; put('p_'+n+'_i',ii,'u16',True); put('p_'+n+'_d',q16(d[K][ii]).T,'i16'); head['poses'][n]=[len(ii),round(float(abs(d[K]).max()),4)]
d=(Gp-N)[K]; ii=np.where(abs(d).max(1)>0.0001)[0]; put('p_grip_i',ii,'u16',True); put('p_grip_d',q16(d[ii]).T,'i16'); head['poses']['grip']=[len(ii),round(float(abs(d).max()),4)]
# the fingers bend at their joints: which finger each point belongs to (1 the thumb, 5 the little one), how far each of its three joints takes it along, and for the right hand how each joint turns until the hand is a fist (an axis times an angle, seen in the rest pose)
rest(neutral,0.0,ROT); R0=rest.R; rest(neutral,1.0,ROT); R1=rest.R; tw_=[]; fg=np.zeros(nv,int); fw=np.zeros((nv,3))
for sd in 'RL':
    for k in range(1,6):
        c=[col('finger%d-%d.%s'%(k,q,sd)) for q in (1,2,3)]; m=c[0]>fw[:,0]; m&=c[0]>0.02; fg[m]=k; fw[m]=np.stack(c,1)[m]
for k in range(1,6):
    G_=np.eye(3)
    for q in (1,2,3): n_='finger%d-%d.R'%(k,q); J1=G_.T@R1[n_]@R0[n_].T; G_=G_@J1; t_=np.arccos(np.clip((np.trace(J1)-1)/2,-1,1)); v_=np.array([J1[2,1]-J1[1,2],J1[0,2]-J1[2,0],J1[1,0]-J1[0,1]]); v_=v_/max(np.linalg.norm(v_),1e-9)*t_; tw_.append([round(float(v_[0]),4),round(float(-v_[1]),4),round(float(-v_[2]),4)])      # (x is turned round at the end: so is a turn)
head['fist']=tw_; put('fing',fg[K],'u8'); put('fingW',(fw[K]*255).round().T,'u8'); print('fist',tw_[3:6],'fingers',np.bincount(fg[K]))
exec(open('light.py').read())
raw=json.dumps(head,separators=(',',':')).encode(); raw=struct.pack('<I',len(raw))+raw; raw+=b' '*((-len(raw))%4)+bytes(blob); co=zlib.compressobj(9,zlib.DEFLATED,-15); z_=co.compress(raw)+co.flush(); open(OUT+'human.bin','wb').write(struct.pack('<I',len(raw))+z_)
print('raw',len(raw),'packed',len(z_)); big=sorted(((head['arrays'][k][1]*(1 if head['arrays'][k][0].startswith('u8') else 2),k) for k in head['arrays'] if len(head['arrays'][k])==3),reverse=True)[:14]; print(big); print(head['poses']); print(len(head['axes']),'axes',round(time.time()-t0,1),'s')
