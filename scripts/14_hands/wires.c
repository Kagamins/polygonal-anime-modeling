// From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Small z-buffer triangle and wire renderer used by sheet.py: gcc -O3 -march=native -o wires wires.c -lm
// Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
// wires: in: w h n ; n*(9 float xyz screen + 3 float rgb) ; z-buffered fill, face id buffer, edges drawn where a pixel is near a triangle's own edge
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int c,char**v){int W,H,n;FILE*f=fopen(v[1],"rb");fread(&W,4,1,f);fread(&H,4,1,f);fread(&n,4,1,f);float lw=atof(v[3]);
float*T=malloc(48L*n);fread(T,48,n,f);fclose(f);float*Z=malloc(4L*W*H);float*C=malloc(12L*W*H);for(long i=0;i<(long)W*H;i++){Z[i]=-1e9;C[i*3]=C[i*3+1]=C[i*3+2]=246;}
for(int k=0;k<n;k++){float*t=T+12*k;float x0=t[0],y0=t[1],z0=t[2],x1=t[3],y1=t[4],z1=t[5],x2=t[6],y2=t[7],z2=t[8];float A=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0);if(fabsf(A)<1e-6)continue;
float l0=hypotf(x2-x1,y2-y1),l1=hypotf(x0-x2,y0-y2),l2=hypotf(x1-x0,y1-y0);float aA=fabsf(A);
int a=fmaxf(0,floorf(fminf(x0,fminf(x1,x2)))),b=fminf(W-1,ceilf(fmaxf(x0,fmaxf(x1,x2)))),p=fmaxf(0,floorf(fminf(y0,fminf(y1,y2)))),q=fminf(H-1,ceilf(fmaxf(y0,fmaxf(y1,y2))));
for(int y=p;y<=q;y++)for(int x=a;x<=b;x++){float X=x+.5f,Y=y+.5f;float w0=((x1-X)*(y2-Y)-(y1-Y)*(x2-X))/A,w1=((x2-X)*(y0-Y)-(y2-Y)*(x0-X))/A,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;float z=w0*z0+w1*z1+w2*z2;long i=(long)y*W+x;if(z<=Z[i])continue;Z[i]=z;
float d=fminf(w0*aA/fmaxf(l0,1e-6),fminf(w1*aA/fmaxf(l1,1e-6),w2*aA/fmaxf(l2,1e-6)));float e=fminf(1,fmaxf(0,(d-lw*.5f)/1.2f));for(int j=0;j<3;j++)C[i*3+j]=t[9+j]*e+(j==0?58:j==1?40:70)*(1-e);}}
unsigned char*o=malloc(3L*W*H);for(long i=0;i<3L*W*H;i++)o[i]=C[i];f=fopen(v[2],"wb");fwrite(o,1,3L*W*H,f);fclose(f);}
