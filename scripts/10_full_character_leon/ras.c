#include <math.h>
#include <string.h>
// uv raster: per texel triangle id and barycentrics (with 1-texel conservative growth done later)
void uvras(int nt,const float*uv,int N,int*id,float*bc){
 for(int i=0;i<N*N;i++)id[i]=-1;
 for(int t=0;t<nt;t++){const float*q=uv+6*t;float x[3],y[3];for(int k=0;k<3;k++){x[k]=q[2*k]*N-.5f;y[k]=q[2*k+1]*N-.5f;}
  float d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);if(fabsf(d)<1e-9f)continue;
  int x0=fmaxf(0,floorf(fminf(x[0],fminf(x[1],x[2]))-1)),x1=fminf(N-1,ceilf(fmaxf(x[0],fmaxf(x[1],x[2]))+1)),y0=fmaxf(0,floorf(fminf(y[0],fminf(y[1],y[2]))-1)),y1=fminf(N-1,ceilf(fmaxf(y[0],fmaxf(y[1],y[2]))+1));
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float b1=((i-x[0])*(y[2]-y[0])-(x[2]-x[0])*(j-y[0]))/d,b2=((x[1]-x[0])*(j-y[0])-(i-x[0])*(y[1]-y[0]))/d,b0=1-b1-b2;
   float e=-1e-4f;if(b0>=e&&b1>=e&&b2>=e){int k=j*N+i;id[k]=t;bc[3*k]=b0;bc[3*k+1]=b1;bc[3*k+2]=b2;}}}
}
// ambient light: ortho depth map per direction, points tested against it
void ao(int nt,const float*P,int np,const float*pt,const float*nr,int nd,const float*dirs,int R,float rad,float bias,float*buf,float*out,float*wsum){
 for(int d=0;d<nd;d++){const float*D=dirs+3*d;float ux,uy,uz;if(fabsf(D[2])<.9f){ux=-D[1];uy=D[0];uz=0;}else{ux=1;uy=0;uz=0;}
  float dd=ux*D[0]+uy*D[1]+uz*D[2];ux-=dd*D[0];uy-=dd*D[1];uz-=dd*D[2];float l=sqrtf(ux*ux+uy*uy+uz*uz);ux/=l;uy/=l;uz/=l;
  float vx=D[1]*uz-D[2]*uy,vy=D[2]*ux-D[0]*uz,vz=D[0]*uy-D[1]*ux;float s=R/2.3f;
  for(int i=0;i<R*R;i++)buf[i]=-1e9f;
  for(int t=0;t<nt;t++){float x[3],y[3],z[3];for(int k=0;k<3;k++){const float*p=P+9*t+3*k;float a=p[0],b=p[1],c=p[2]-.94f;x[k]=(a*ux+b*uy+c*uz)*s+R/2;y[k]=(a*vx+b*vy+c*vz)*s+R/2;z[k]=a*D[0]+b*D[1]+c*D[2];}
   float e=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);if(fabsf(e)<1e-6f)continue;
   int x0=fmaxf(0,floorf(fminf(x[0],fminf(x[1],x[2])))),x1=fminf(R-1,ceilf(fmaxf(x[0],fmaxf(x[1],x[2])))),y0=fmaxf(0,floorf(fminf(y[0],fminf(y[1],y[2])))),y1=fminf(R-1,ceilf(fmaxf(y[0],fmaxf(y[1],y[2]))));
   for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float b1=((i-x[0])*(y[2]-y[0])-(x[2]-x[0])*(j-y[0]))/e,b2=((x[1]-x[0])*(j-y[0])-(i-x[0])*(y[1]-y[0]))/e,b0=1-b1-b2;if(b0<0||b1<0||b2<0)continue;float zz=b0*z[0]+b1*z[1]+b2*z[2];if(zz>buf[j*R+i])buf[j*R+i]=zz;}}
  for(int q=0;q<np;q++){float c=nr[3*q]*D[0]+nr[3*q+1]*D[1]+nr[3*q+2]*D[2];if(c<=.05f)continue;float a=pt[3*q]+nr[3*q]*bias,b=pt[3*q+1]+nr[3*q+1]*bias,cc=pt[3*q+2]+nr[3*q+2]*bias-.94f;
   float X=(a*ux+b*uy+cc*uz)*s+R/2,Y=(a*vx+b*vy+cc*vz)*s+R/2,Z=a*D[0]+b*D[1]+cc*D[2];int i=(int)(X+.5f),j=(int)(Y+.5f);float occ=0;if(i>=0&&j>=0&&i<R&&j<R){float h=buf[j*R+i]-Z;if(h>.0025f)occ=h<rad?1.f:fmaxf(0,1-(h-rad)/rad);}
   out[q]+=c*(1-occ);wsum[q]+=c;}
 }}
