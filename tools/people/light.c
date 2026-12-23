// for light.py: rays from every point of the skin, out into the open and back through the body
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef float F; static F *T; static int *C; static int nt;
static F hit(const F*o,const F*d,int c,F far,F eps){ F best=far; for(int i=0;i<nt;i++){ if(C[i]!=c) continue; const F*t=T+i*9; F px=d[1]*t[8]-d[2]*t[7],py=d[2]*t[6]-d[0]*t[8],pz=d[0]*t[7]-d[1]*t[6]; F det=t[3]*px+t[4]*py+t[5]*pz; if(fabsf(det)<1e-12f) continue; F inv=1.f/det, sx=o[0]-t[0],sy=o[1]-t[1],sz=o[2]-t[2]; F u=(sx*px+sy*py+sz*pz)*inv; if(u<0||u>1) continue; F qx=sy*t[5]-sz*t[4],qy=sz*t[3]-sx*t[5],qz=sx*t[4]-sy*t[3]; F v=(d[0]*qx+d[1]*qy+d[2]*qz)*inv; if(v<0||u+v>1) continue; F r=(t[6]*qx+t[7]*qy+t[8]*qz)*inv; if(r>eps&&r<best) best=r; } return best; }
int main(int a,char**v){ FILE*f=fopen(v[1],"rb"); int nv; if(!f||fread(&nt,4,1,f)<1||fread(&nv,4,1,f)<1) return 1; T=malloc(nt*36); C=malloc(nt*4); F*P=malloc(nv*24); int*K=malloc(nv*4); if(fread(T,36,nt,f)<nt||fread(C,4,nt,f)<nt||fread(P,24,nv,f)<nv||fread(K,4,nv,f)<nv) return 1; fclose(f); F*O=malloc(nv*8); const int R=80;
#pragma omp parallel for schedule(dynamic,64) num_threads(2)
 for(int i=0;i<nv;i++){ const F*p=P+i*6,*n=p+3; F t[3]={fabsf(n[1])<.9f?0:1.f,fabsf(n[1])<.9f?1.f:0,0},x[3]={n[1]*t[2]-n[2]*t[1],n[2]*t[0]-n[0]*t[2],n[0]*t[1]-n[1]*t[0]}; F l=sqrtf(x[0]*x[0]+x[1]*x[1]+x[2]*x[2]); for(int k=0;k<3;k++)x[k]/=l; F y[3]={n[1]*x[2]-n[2]*x[1],n[2]*x[0]-n[0]*x[2],n[0]*x[1]-n[1]*x[0]}; F s=0; F o[3]={p[0]+n[0]*4e-4f,p[1]+n[1]*4e-4f,p[2]+n[2]*4e-4f};
  for(int r=0;r<R;r++){ F u=(r+.5f)/R,ph=r*2.39996323f,sr=sqrtf(u),cz=sqrtf(1-u),cx=cosf(ph)*sr,cy=sinf(ph)*sr,d[3]; for(int k=0;k<3;k++)d[k]=x[k]*cx+y[k]*cy+n[k]*cz; F h=hit(o,d,K[i],.12f,1e-5f); s+=h>=.12f?1.f:sqrtf(h/.12f)*.6f; } O[i*2]=s/R;
  F th=0; F q[3]={p[0]-n[0]*5e-4f,p[1]-n[1]*5e-4f,p[2]-n[2]*5e-4f}; for(int r=0;r<12;r++){ F u=(r+.5f)/12*.20f,ph=r*2.39996323f,sr=sqrtf(u),cz=sqrtf(1-u),d[3]; for(int k=0;k<3;k++)d[k]=x[k]*cosf(ph)*sr+y[k]*sinf(ph)*sr-n[k]*cz; th+=hit(q,d,K[i],.03f,2e-4f)/12; } O[i*2+1]=th; }
 f=fopen(v[2],"wb"); fwrite(O,8,nv,f); fclose(f); return 0; }
