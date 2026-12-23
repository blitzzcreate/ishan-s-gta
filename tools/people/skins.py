# the skins (CC0): the head by itself, upright; arms, hands, legs and feet on one picture, with nothing on the trunk but its mean color
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
exec(open('pack2.py').read().split("# ---- the surface sampled")[0])
T_=MHDIR+'textures/'; O_=OUT; W=2048
SET={'yfl':'young_lightskinned_female_diffuse3','yml':'young_lightskinned_male_diffuse2','ofl':'old_lightskinned_female_diffuse','oml':'old_lightskinned_male_diffuse','yfd':'young_darkskinned_female_diffuse','ymd':'young_darkskinned_male_diffuse','ofd':'middleage_darkskinned_female_diffuse','omd':'old_darkskinned_male_diffuse'}
kf_=k
px=lambda t:(t[0]*W,(1-t[1])*W)
def fill(sel,grow):      # the faces of some parts as a mask on the picture
    m=Image.new('L',(W,W),0); d=ImageDraw.Draw(m); [d.polygon([px(VT[a]) for a in t_],fill=255) for t_ in t[sel]]; return m.filter(ImageFilter.MaxFilter(grow)) if grow>1 else m
used=fill(P_>=0,13); used_h=fill(np.isin(kf_,['head','mouth','socket']),13); trunk=fill((P_==2),9); blur=trunk.filter(ImageFilter.GaussianBlur(26)); limbs=fill(np.isin(P_,[1,3,4,7,8]),1); tot=0
for n,f in SET.items():
    im=Image.open(T_+f+'.png').convert('RGB'); A0=np.asarray(im).astype(float); mh=np.median(A0[np.asarray(fill(P_==1,1))>0],0); uh=np.asarray(used_h.filter(ImageFilter.GaussianBlur(2)))[:,:,None]/255.0; im=Image.fromarray((A0*uh+mh*(1-uh)).round().astype(np.uint8)); a=im.crop((round(.64*W),round(.18*W),W,round(.86*W))).transpose(Image.ROTATE_270); a.save(O_+f'skin_{n}.webp',quality=84,method=6); tot+=os.path.getsize(O_+f'skin_{n}.webp'); print(n,a.size,os.path.getsize(O_+f'skin_{n}.webp'))
for n,f in (('l',SET['yfl']),('d',SET['ymd'])):
    im=Image.open(T_+f+'.png').convert('RGB'); A_=np.asarray(im).astype(float); ma=np.asarray(limbs)>0; mean=np.median(A_[ma],0); k=np.asarray(blur)[:,:,None]/255.0; k=np.clip(k*1.6,0,1);  ub=np.asarray(used.filter(ImageFilter.GaussianBlur(2)))[:,:,None]/255.0; A_=A_*ub+mean*(1-ub); im=Image.fromarray(A_.round().astype(np.uint8)); B_=A_*(1-k)+mean*k; im2=Image.fromarray(B_.round().astype(np.uint8))
    S_=Image.new('RGB',(1024,1024),tuple(int(v) for v in mean)); tr=im2.crop((0,0,round(.76*W),round(.86*W))).resize((512,580),Image.LANCZOS); S_.paste(tr,(0,0)); hands=im.crop((round(.355*W),round(.80*W),round(.765*W),W)).resize((840,410),Image.LANCZOS); S_.paste(hands,(0,600)); feet=im.crop((round(.015*W),round(.825*W),round(.375*W),W)).resize((500,243),Image.LANCZOS); S_.paste(feet,(520,0))
    S_.save(O_+f'skin_body_{n}.webp',quality=84,method=6); tot+=os.path.getsize(O_+f'skin_body_{n}.webp'); print(n,os.path.getsize(O_+f'skin_body_{n}.webp'),mean)
print('total',tot)
