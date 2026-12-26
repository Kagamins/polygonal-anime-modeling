#include <math.h>
#include <stdlib.h>
// z-buffer: v (x right px, y down px, z towards the viewer), out triangle number and depth, barycentric
void ras(const float*v,const int*f,int nf,int w,int h,int*id,float*zb,float*bc){
 for(int i=0;i<w*h;i++){id[i]=-1;zb[i]=-1e30f;}
 for(int t=0;t<nf;t++){const float*a=v+3*f[3*t],*b=v+3*f[3*t+1],*c=v+3*f[3*t+2];
  float d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(d)<1e-9f)continue;
  int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));
  if(x0<0)x0=0;if(y0<0)y0=0;if(x1>w-1)x1=w-1;if(y1>h-1)y1=h-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;
   float u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/d,q=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/d,r=1-u-q;
   if(u<-1e-5f||q<-1e-5f||r<-1e-5f)continue;float z=u*a[2]+q*b[2]+r*c[2];int k=y*w+x;if(z>zb[k]){zb[k]=z;id[k]=t;bc[3*k]=u;bc[3*k+1]=q;bc[3*k+2]=r;}}}}
