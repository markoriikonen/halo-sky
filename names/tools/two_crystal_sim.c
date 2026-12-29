/* Two-crystal halo Monte Carlo. Hexagonal prisms, n = 1.31, unpolarised Fresnel, random choice between reflection and refraction.
   usage: sim popA popB|- h glow N seed out
     popA, popB : p plate, c column, y Parry, r random; "-" as popB = single scattering
     h          : light elevation in degrees (negative = light from below, e.g. reflected in water); glow > 0 = a ring of light at elevation h..h+glow instead
     environment variables: PCA height/diameter of the plates (default 0.25; the scores use 0.1), TC and TY tilt of columns and Parry crystals, STRIP a file for the rays near the solar vertical
     classes 18-23 = Parry 35, 64, 53, 46, 48, 57
   out: int32 M, then for each class pair k = classA*24+classB: int32 k and M float32 counts on a sky grid folded about the solar vertical (1 degree bands). */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#define NI 1.31
#define PI 3.14159265358979323846
static uint64_t s[2];
static inline double U(void){uint64_t a=s[0],b=s[1];s[0]=b;a^=a<<23;s[1]=a^b^(a>>17)^(b>>26);return ((s[1]+b)>>11)*(1.0/9007199254740992.0);}
static double G(void){double u=U()+1e-300,v=U();return sqrt(-2*log(u))*cos(2*PI*v);}
typedef struct{double x,y,z;}V;
static inline double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V add(V a,V b,double k){V r={a.x+k*b.x,a.y+k*b.y,a.z+k*b.z};return r;}
static inline V cross(V a,V b){V r={a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};return r;}
static inline V nrm(V a){double l=sqrt(dot(a,a));V r={a.x/l,a.y/l,a.z/l};return r;}
/* crystal: c axis along local z, prism face k=3..8 normal at (k-3)*60 deg from local x; apothem 1, half height H */
typedef struct{double H,area[8];V n[8];double d[8];}X; /* index 0:face1 1:face2 2..7: faces 3..8 */
static X P[256];
static double tilt[256];
static void mk(int p,double ca,double t){X*q=&P[p];double side=2/sqrt(3.);q->H=ca*side; /* c/a = height / diameter(2*side) */
  double A=1.5*sqrt(3.)*side*side;q->area[0]=q->area[1]=A;q->n[0]=(V){0,0,1};q->n[1]=(V){0,0,-1};q->d[0]=q->d[1]=q->H;
  for(int k=0;k<6;k++){double a=k*PI/3;q->n[2+k]=(V){cos(a),sin(a),0};q->area[2+k]=side*2*q->H;q->d[2+k]=1;}tilt[p]=t;}
static double Amax[256];
/* orientation: rows R0,R1,R2 = lab vectors of local x,y,z axes */
static void orient(int p,V*ex,V*ey,V*ez){
  double az=2*PI*U();V c,up={0,0,1};
  if(p=='r'){double u=2*U()-1,f=2*PI*U(),r=sqrt(1-u*u);c=(V){r*cos(f),r*sin(f),u};V t=fabs(c.z)<0.9?up:(V){1,0,0};V a=nrm(cross(t,c)),b=cross(c,a);double g=2*PI*U();
    *ex=add((V){a.x*cos(g),a.y*cos(g),a.z*cos(g)},b,sin(g));*ez=c;*ey=cross(*ez,*ex);return;}
  double t=fabs(tilt[p]*G())*PI/180;
  if(p=='p'){double tx=tilt[p]*G()*PI/180,ty=tilt[p]*G()*PI/180;c=nrm((V){tx,ty,1});V a=nrm(cross((V){0,1,0},c)),b=cross(c,a);double g=az;
    *ex=add((V){a.x*cos(g),a.y*cos(g),a.z*cos(g)},b,sin(g));*ez=c;*ey=cross(*ez,*ex);return;}
  t=tilt[p]*G()*PI/180;c=(V){cos(az)*cos(t),sin(az)*cos(t),sin(t)};
  V hz=nrm(cross(up,c)),u2=cross(c,hz); /* u2 = upward vector normal to c */
  double g=(p=='c')?2*PI*U():tilt[p]*G()*PI/180;
  *ex=add((V){u2.x*cos(g),u2.y*cos(g),u2.z*cos(g)},hz,sin(g));*ez=c;*ey=cross(*ez,*ex);}
static double fresT(double ci,double n1,double n2,double*ct){double st=n1/n2*sqrt(fmax(0,1-ci*ci));if(st>=1){*ct=0;return 0;}*ct=sqrt(1-st*st);
  double a=(n1*ci-n2**ct)/(n1*ci+n2**ct),b=(n1**ct-n2*ci)/(n1**ct+n2*ci);return 1-0.5*(a*a+b*b);}
/* scatter: d = travel direction in lab; returns new travel direction, path (face digits), weight ok */
static int scatter(int p,V d,V*out,int*path,int*np){
  X*q=&P[p];V ex,ey,ez,l;double pr[8],tot;
  for(;;){orient(p,&ex,&ey,&ez);l=(V){dot(d,ex),dot(d,ey),dot(d,ez)};tot=0;
    for(int k=0;k<8;k++){double c=-dot(l,q->n[k]);pr[k]=c>0?c*q->area[k]:0;tot+=pr[k];}
    if(U()*Amax[p]<tot)break;}
  double r=U()*tot;int f=0;for(f=0;f<7;f++){if(r<pr[f])break;r-=pr[f];}
  V x;double side=2/sqrt(3.);
  if(f<2){for(;;){double a=(2*U()-1)*side,b=(2*U()-1)*side;int ok=1;for(int k=0;k<6;k++)if(a*q->n[2+k].x+b*q->n[2+k].y>1){ok=0;break;}if(ok){x=(V){a,b,q->n[f].z*q->H};break;}}}
  else{double s1=(U()-0.5)*side;V n=q->n[f];x=(V){n.x-n.y*s1,n.y+n.x*s1,(2*U()-1)*q->H};}
  *np=0;path[(*np)++]=f+1;
  double ci=-dot(l,q->n[f]),ct,T=fresT(ci,1,NI,&ct);V v;
  if(U()>=T){v=add(l,q->n[f],2*ci);goto done;}
  v=nrm(add((V){l.x/NI,l.y/NI,l.z/NI},q->n[f],ci/NI-ct));
  for(int it=0;it<14;it++){double best=1e9;int g=-1;
    for(int k=0;k<8;k++){if(k==f)continue;double vn=dot(v,q->n[k]);if(vn<=1e-12)continue;double t=(q->d[k]-dot(x,q->n[k]))/vn;if(t<best){best=t;g=k;}}
    if(g<0)return 0;x=add(x,v,best);f=g;if(*np<16)path[(*np)++]=g+1;
    ci=dot(v,q->n[g]);T=fresT(ci,NI,1,&ct);
    if(U()<T){v=nrm(add((V){v.x*NI,v.y*NI,v.z*NI},q->n[g],ct-ci*NI));goto done;}
    v=add(v,q->n[g],-2*ci);}
  return 0;
 done:*out=(V){v.x*ex.x+v.y*ey.x+v.z*ez.x,v.x*ex.y+v.y*ey.y+v.z*ez.y,v.x*ex.z+v.y*ey.z+v.z*ez.z};return 1;}
/* classes from the raypath */
enum{FWD=0,W60,W60B,W60BB,ZEN,HOR,ZENX,PCI,FLIPB,FLIPPC,PARV,PARC,PARO,EXTB,EXTP,OTH};
static int cls(int p,const int*a,int n){
  int e=a[0],x=a[n-1],nb=0,npr=0;for(int i=1;i<n-1;i++){if(a[i]<3)nb++;else npr++;}
  if(n==1)return e<3?EXTB:EXTP;
  if(e>2&&x>2){int df=abs(e-x);if(df>3)df=6-df;
    if(p=='y'){int hr=0;for(int i=1;i<n-1;i++)if(a[i]==3||a[i]==6)hr++;
      if(df==2&&n==2){if(e==3)return 18;if(e==6)return 19;if(x==3)return 20;if(x==6)return 21;return (e==4||e==8)?22:23;}
      if(df==3&&n==2)return FWD;return OTH;}
    if(df==2&&npr==0)return nb%2?W60B:W60;
    if(df==3&&npr==0)return nb%2?FLIPB:FWD;
    if(p=='p')return nb%2?FLIPPC:PCI;return OTH;}
  if(e<3&&x<3){if(p=='p'){if(e==x)return npr?FLIPPC:FLIPB;return npr?(nb%2?FLIPPC:PCI):FWD;}return n==2?FWD:OTH;}
  /* basal-prism */
  if(p=='p'||p=='y'){if(n==2)return (p=='p')?(e<3?ZEN:HOR):((e==3||e==6)?ZEN:((x==3||x==6)?HOR:OTH));if(p=='p'&&nb==0)return ZENX;return OTH;}
  return n==2?ZEN:OTH;}
static void setup(void){mk('p',getenv("PCA")?atof(getenv("PCA")):0.25,0.7);mk('c',2.5,getenv("TC")?atof(getenv("TC")):0.7);mk('y',1.5,getenv("TY")?atof(getenv("TY")):0.4);mk('r',1.0,0);
  for(const char*c="pcyr";*c;c++){double m=0;X*q=&P[(int)*c];for(int i=0;i<200000;i++){double u=2*U()-1,f=2*PI*U(),r=sqrt(1-u*u),t=0;V l={r*cos(f),r*sin(f),u};for(int k=0;k<8;k++){double z=-dot(l,q->n[k]);if(z>0)t+=z*q->area[k];}if(t>m)m=t;}Amax[(int)*c]=m*1.01;}}

enum{P120=16,F120=17,NC=24};
static int NL[180],OF[181];
static int cell(V e){double el=asin(fmax(-1,fmin(1,e.z)))*180/PI;int b=(int)floor(el+90);if(b<0)b=0;if(b>179)b=179;double az=fabs(atan2(e.y,e.x));int k=(int)(az/PI*NL[b]);if(k>=NL[b])k=NL[b]-1;return OF[b]+k;}
static int sub(int p,int c,V d,V e){if(dot(d,e)>1-1e-8)return FWD;if(p=='y'&&c>=EXTB&&c<=OTH){double a0=fabs(atan2(d.x*e.y-d.y*e.x,d.x*e.x+d.y*e.y))*180/PI,de=fabs(asin(d.z)+asin(e.z))*180/PI;if(a0<2.5&&de<2.5)return FLIPB;return c;}if(p!='p')return c;if(c!=PCI&&c!=FLIPPC)return c;double a=fabs(atan2(d.x*e.y-d.y*e.x,d.x*e.x+d.y*e.y))*180/PI;if(fabs(a-120)<1.5)return c==PCI?P120:F120;return c;}
/* ms2 popA popB|- h glow N seed out ; glow>0: source is a ring of light at elevation 0..glow instead of a point */
int main(int ac,char**av){int A=av[1][0],B=av[2][0];double h=atof(av[3])*PI/180,gl=atof(av[4])*PI/180;long N=atol(av[5]);uint64_t sd=strtoull(av[6],0,10);int two=B!='-';
  s[0]=sd*0x9E3779B97F4A7C15ull+1;s[1]=sd^0xD1B54A32D192ED03ull;for(int i=0;i<50;i++)U();setup();
  OF[0]=0;for(int b=0;b<180;b++){NL[b]=(int)ceil(180*cos((b-89.5)*PI/180));OF[b+1]=OF[b]+NL[b];}
  int M=OF[180];float*Hs=calloc((size_t)NC*NC*M,4);int pa[16],na;FILE*fs=getenv("STRIP")?fopen(getenv("STRIP"),"wb"):0;
  for(long i=0;i<N;i++){double hh=h,az=0;if(gl>0){hh=h+gl*U();az=2*PI*U();}V d={-cos(hh)*cos(az),-cos(hh)*sin(az),-sin(hh)},e;
    if(!scatter(A,d,&e,pa,&na))continue;int ca=sub(A,cls(A,pa,na),d,e),cb=0;
    if(two){if(ca==FWD)continue;V g;if(!scatter(B,e,&g,pa,&na))continue;cb=sub(B,cls(B,pa,na),e,g);if(cb==FWD)continue;e=g;}
    V q={-e.x,-e.y,-e.z};if(fs){double az=fabs(atan2(q.y,q.x))*180/PI;if(az<4){float o[4]={(float)(asin(q.z)*180/PI),(float)az,(float)ca,(float)cb};fwrite(o,4,4,fs);}}Hs[((size_t)ca*NC+cb)*M+cell(q)]+=1;}
  FILE*fo=fopen(av[7],"wb");fwrite(&M,4,1,fo);
  for(int k=0;k<NC*NC;k++){double t=0;for(int j=0;j<M;j++)t+=Hs[(size_t)k*M+j];if(t>0){fwrite(&k,4,1,fo);fwrite(Hs+(size_t)k*M,4,M,fo);}}
  fclose(fo);if(fs)fclose(fs);return 0;}
