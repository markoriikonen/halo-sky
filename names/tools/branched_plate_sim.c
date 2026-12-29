/* Halo Monte Carlo for one branched (stellar / sectored) plate in plate orientation: a prism whose cross-section is a non-convex polygon.
   Light may leave a branch and meet another branch of the same crystal. All side faces are ordinary prism faces (normals at multiples of 60 deg), numbered 3..8; 1 top, 2 bottom.
   usage: branch h tilt w L notch H N seed n out
     w half width of a branch, L length of its straight sides from the centre, notch >0: distance of a flat face in the notch (0 = sharp notch), H half thickness
   out: records of 24 bytes: float el, float az(signed), char path[16]  ('|' = left the crystal and met it again; lower-case a..h = reflected from outside at that face) */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#define PI 3.14159265358979323846
static uint64_t s[2];
static inline double U(void){uint64_t a=s[0],b=s[1];s[0]=b;a^=a<<23;s[1]=a^b^(a>>17)^(b>>26);return ((s[1]+b)>>11)*(1.0/9007199254740992.0);}
static double G(void){double u=U()+1e-300,v=U();return sqrt(-2*log(u))*cos(2*PI*v);}
typedef struct{double x,y,z;}V;
static double NI=1.31;
static int ne;static double ax[64],ay[64],bx[64],by[64],nx[64],ny[64];static int fc[64];static double H,Rm;
static void edge(double x1,double y1,double x2,double y2){double dx=x2-x1,dy=y2-y1,l=hypot(dx,dy);if(l<1e-9)return;ax[ne]=x1;ay[ne]=y1;bx[ne]=x2;by[ne]=y2;nx[ne]=dy/l;ny[ne]=-dx/l;
  double a=atan2(ny[ne],nx[ne])*180/PI;int k=(int)lround(a/60);fc[ne]=((k%6)+6)%6+3;if(fabs(a-60*k)>1e-6){fprintf(stderr,"face not along a prism direction %f\n",a);exit(1);}ne++;}
static void build(double w,double L,double nt){double px[64],py[64];int n=0;
  for(int k=0;k<6;k++){double f=(30+60*k)*PI/180,ux=cos(f),uy=sin(f),vx=-uy,vy=ux; /* branch axis u, left normal v */
    double tip=L+w/sqrt(3.);
    /* right side start: notch on the right, then right shoulder, tip, left shoulder, then notch on the left */
    if(nt>2*w+1e-9||nt==0){double d=2*w;if(nt>0){ /* flat notch at distance nt along the direction f-30: point on the right side */
        double t=(nt-w*0.5)/cos(PI/6);px[n]=ux*t-vx*w;py[n++]=uy*t-vy*w;}
      else{double g=f-PI/6;px[n]=d*cos(g);py[n++]=d*sin(g);}}
    px[n]=ux*L-vx*w;py[n++]=uy*L-vy*w;px[n]=ux*tip;py[n++]=uy*tip;px[n]=ux*L+vx*w;py[n++]=uy*L+vy*w;
    if(nt>2*w+1e-9){double t=(nt-w*0.5)/cos(PI/6);px[n]=ux*t+vx*w;py[n++]=uy*t+vy*w;}}
  for(int i=0;i<n;i++)edge(px[i],py[i],px[(i+1)%n],py[(i+1)%n]);Rm=0;for(int i=0;i<n;i++)Rm=fmax(Rm,hypot(px[i],py[i]));}
static int inside(double x,double y){int c=0;for(int i=0;i<ne;i++)if((ay[i]>y)!=(by[i]>y)&&x<(bx[i]-ax[i])*(y-ay[i])/(by[i]-ay[i])+ax[i])c=!c;return c;}
/* next hit. in=1 inside. returns edge index, -1 top, -2 bottom, -9 none */
static int next(V x,V v,int in,int from,double*tb){double b=1e18;int g=-9;
  for(int i=0;i<ne;i++){if(i==from)continue;double vn=v.x*nx[i]+v.y*ny[i];if(in?vn<=1e-12:vn>=-1e-12)continue;double t=((ax[i]-x.x)*nx[i]+(ay[i]-x.y)*ny[i])/vn;if(t<=1e-10||t>=b)continue;
    double qx=x.x+t*v.x,qy=x.y+t*v.y,l2=(bx[i]-ax[i])*(bx[i]-ax[i])+(by[i]-ay[i])*(by[i]-ay[i]),u=((qx-ax[i])*(bx[i]-ax[i])+(qy-ay[i])*(by[i]-ay[i]))/l2;if(u<0||u>1)continue;b=t;g=i;}
  if(in){if(v.z>1e-12&&from!=-1){double t=(H-x.z)/v.z;if(t<b){b=t;g=-1;}}if(v.z<-1e-12&&from!=-2){double t=(-H-x.z)/v.z;if(t<b){b=t;g=-2;}}}
  else{if(g>=0&&fabs(x.z+b*v.z)>H)g=-9;
    if(from==-7){ /* first entry: also the flat faces */
      if(v.z<-1e-12){double t=(H-x.z)/v.z;if(t>0&&(g==-9||t<b)&&inside(x.x+t*v.x,x.y+t*v.y)){b=t;g=-1;}}
      if(v.z>1e-12){double t=(-H-x.z)/v.z;if(t>0&&(g==-9||t<b)&&inside(x.x+t*v.x,x.y+t*v.y)){b=t;g=-2;}}}}
  *tb=b;return g;}
static double fres(double ci,double n1,double n2,double*ct){double st=n1/n2*sqrt(fmax(0,1-ci*ci));if(st>=1){*ct=0;return 0;}*ct=sqrt(1-st*st);
  double a=(n1*ci-n2**ct)/(n1*ci+n2**ct),b=(n1**ct-n2*ci)/(n1**ct+n2*ci);return 1-0.5*(a*a+b*b);}
int main(int c,char**a){double h=atof(a[1])*PI/180,tilt=atof(a[2])*PI/180;build(atof(a[3]),atof(a[4]),atof(a[5]));H=atof(a[6]);long N=atol(a[7]);uint64_t sd=strtoull(a[8],0,10);NI=atof(a[9]);
  s[0]=sd*0x9E3779B97F4A7C15ull+1;s[1]=sd^0xD1B54A32D192ED03ull;for(int i=0;i<50;i++)U();FILE*fo=fopen(a[10],"wb");
  double R=sqrt(Rm*Rm+H*H);V d0={-cos(h),0,-sin(h)},e1={0,1,0},e2={-sin(h),0,cos(h)};long hit=0;
  for(long it=0;it<N;it++){
    /* orientation: tilt then spin */
    double g=2*PI*U(),tx=tilt*G(),ty=tilt*G();V cz={tx,ty,1};double l=sqrt(tx*tx+ty*ty+1);cz.x/=l;cz.y/=l;cz.z/=l;
    V p={cz.z,0,-cz.x};l=sqrt(p.x*p.x+p.z*p.z);p.x/=l;p.z/=l;V q={cz.y*p.z-cz.z*p.y,cz.z*p.x-cz.x*p.z,cz.x*p.y-cz.y*p.x};
    V X={p.x*cos(g)+q.x*sin(g),p.y*cos(g)+q.y*sin(g),p.z*cos(g)+q.z*sin(g)},Y={-p.x*sin(g)+q.x*cos(g),-p.y*sin(g)+q.y*cos(g),-p.z*sin(g)+q.z*cos(g)};
    double r=R*sqrt(U()),f=2*PI*U();V o={e1.x*r*cos(f)+e2.x*r*sin(f)-3*R*d0.x,e1.y*r*cos(f)+e2.y*r*sin(f)-3*R*d0.y,e2.z*r*sin(f)-3*R*d0.z};
    #define L3(P) (V){P.x*X.x+P.y*X.y+P.z*X.z,P.x*Y.x+P.y*Y.y+P.z*Y.z,P.x*cz.x+P.y*cz.y+P.z*cz.z}
    V x=L3(o),v=L3(d0);int in=0,from=-7,np=0;char path[16];memset(path,0,16);double t;int bad=0;
    for(int st=0;st<40;st++){int i=next(x,v,in,from,&t);if(i==-9){if(in||st==0)bad=1;break;}
      x.x+=t*v.x;x.y+=t*v.y;x.z+=t*v.z;V n=i>=0?(V){nx[i],ny[i],0}:(V){0,0,i==-1?1.:-1.};int face=i>=0?fc[i]:-i;double vn=v.x*n.x+v.y*n.y+v.z*n.z,ct,T;
      if(!in){ if(st>0&&np<15)path[np++]='|';double ci=-vn;T=fres(ci,1,NI,&ct);if(U()<T){double k=ci/NI-ct;v=(V){v.x/NI+k*n.x,v.y/NI+k*n.y,v.z/NI+k*n.z};in=1;if(np<15)path[np++]='0'+face;}
        else{v=(V){v.x+2*ci*n.x,v.y+2*ci*n.y,v.z+2*ci*n.z};if(np<15)path[np++]='a'+face-1;}}
      else{double ci=vn;T=fres(ci,NI,1,&ct);if(np<15)path[np++]='0'+face;if(U()<T){double k=ct-ci*NI;v=(V){v.x*NI+k*n.x,v.y*NI+k*n.y,v.z*NI+k*n.z};in=0;if(i<0){from=i;break;}}
        else v=(V){v.x-2*ci*n.x,v.y-2*ci*n.y,v.z-2*ci*n.z};}
      from=i;double m=sqrt(v.x*v.x+v.y*v.y+v.z*v.z);v.x/=m;v.y/=m;v.z/=m;if(st==39)bad=1;}
    if(bad)continue;hit++;
    V e={v.x*X.x+v.y*Y.x+v.z*cz.x,v.x*X.y+v.y*Y.y+v.z*cz.y,v.x*X.z+v.y*Y.z+v.z*cz.z};
    float o2[2]={(float)(asin(fmax(-1,fmin(1,-e.z)))*180/PI),(float)(atan2(-e.y,-e.x)*180/PI)};
    fwrite(o2,4,2,fo);fwrite(path,1,16,fo);}
  fclose(fo);printf("%ld\n",hit);return 0;}
