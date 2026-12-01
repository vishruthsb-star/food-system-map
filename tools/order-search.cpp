// Order search (optional tool). Finds the left-to-right order of the 13 pills
// and 9 circles that gives short, non-crossing curves when both arcs are evenly
// spaced. Re-run it ONLY if the connections in data.js change.
//
// Build + run:   g++ -O2 -o order-search tools/order-search.cpp && ./order-search 5
// Output:        "V ..." = pill order, "C ..." = circle order (indices into the
//                ORIGINAL lists below). Copy the resulting names into data.js.
//
// ORIGINAL index lists (not the order in data.js):
//   Visions  0 A Connected Food Network   1 Lasting Government Support   2 Stronger Institutional Support
//            3 Land for Growing Food      4 Viable Small Farms           5 A Thriving Local Food Economy
//            6 Nourishing Food for Everyone 7 Stronger Communities Through Food 8 A Caring Relationship with Nature
//            9 Connecting People to Local Food 10 More Local and Native Food 11 Affordable, Diverse Local Food
//            12 Growing and Gathering Your Own Food
//   Clusters 0 Coordination, Trust & Shared Capacity  1 Policy Support  2 Fit-for-Purpose Funding
//            3 Secure Land Access  4 Small Farm Viability  5 The Missing Middle
//            6 Community Food Access & Health  7 Consumer Education & Engagement  8 Building Capacity for Self-Sufficiency
// EV/EC below are the 14 explicit links as (vision index, cluster index).
// W[] holds measured pill widths in px (Montserrat 14px); RI/RO must match
// R_INNER/R_OUTER in map.js.
#include <bits/stdc++.h>
using namespace std;
typedef double D;
int EV[14]={0,1,2,5,3,4,6,7,8,8,9,10,11,12}, EC[14]={0,1,2,5,3,4,6,6,6,8,7,7,7,8};
D W[13]={235.578,245.453,251.031,202.859,176.219,261.156,249.094,302.516,278.469,271.906,235.922,252.813,316.172};
const D H=34; D RI=500,RO=640,KF=0.4;
struct R{D cx,cy,l,t,r,b;};
R rect(D deg,D w){D t=deg*M_PI/180,ux=-cos(t),uy=-sin(t);D off=fabs(ux)*w/2+fabs(uy)*H/2;D cx=(RO+off)*ux,cy=(RO+off)*uy;return {cx,cy,cx-w/2,cy-H/2,cx+w/2,cy+H/2};}
D rd(const R&a,const R&b){return hypot(max({a.l-b.r,b.l-a.r,0.0}),max({a.t-b.b,b.t-a.b,0.0}));}
int vo[13],co[9]; D vdeg[13]; R vr[13]; D cx_[9],cy_[9],cang[9];
void layout(){
  auto solve=[&](D g,D*d){d[0]=6;for(int k=1;k<13;k++){R p=rect(d[k-1],W[vo[k-1]]);D x=d[k-1];while(rd(p,rect(x,W[vo[k]]))<g&&x<215)x+=0.2;d[k]=x;}};
  D lo=0,hi=200,d[13];for(int i=0;i<13;i++){D g=(lo+hi)/2;solve(g,d);if(d[12]<=174)lo=g;else hi=g;}
  solve(lo,d);for(int k=0;k<13;k++){vdeg[vo[k]]=d[k];vr[vo[k]]=rect(d[k],W[vo[k]]);}
  for(int j=0;j<9;j++){D a=(10+160.0*j/8);cang[co[j]]=a;D t=a*M_PI/180;cx_[co[j]]=-RI*cos(t);cy_[co[j]]=-RI*sin(t);}
}
struct P{D x,y;};
bool X(P a,P b,P c,P d){auto o=[](P a,P b,P c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);};return o(c,d,a)*o(c,d,b)<0&&o(a,b,c)*o(a,b,d)<0;}
const int NS=20; P curve[14][NS+1];
D cost(int&crs,int&thr,D&mind){
  layout();
  for(int e=0;e<14;e++){
    int v=EV[e],c=EC[e];R&r=vr[v];D dx=cx_[c]-r.cx,dy=cy_[c]-r.cy;D s=min((r.r-r.l)/2/max(fabs(dx),1e-9),(r.b-r.t)/2/max(fabs(dy),1e-9));
    P p0={r.cx+dx*s,r.cy+dy*s},p3={cx_[c],cy_[c]};D L=hypot(p3.x-p0.x,p3.y-p0.y),k=KF*L;
    D vl=hypot(r.cx,r.cy),cl=hypot(cx_[c],cy_[c]);
    P p1={p0.x-r.cx/vl*k,p0.y-r.cy/vl*k},p2={p3.x+cx_[c]/cl*k,p3.y+cy_[c]/cl*k};
    for(int i=0;i<=NS;i++){D t=(D)i/NS,u=1-t;curve[e][i]={u*u*u*p0.x+3*u*u*t*p1.x+3*u*t*t*p2.x+t*t*t*p3.x,u*u*u*p0.y+3*u*u*t*p1.y+3*u*t*t*p2.y+t*t*t*p3.y};}
  }
  crs=0;thr=0;mind=1e9;D dev=0;
  for(int a=0;a<14;a++){
    dev+=pow(vdeg[EV[a]]-cang[EC[a]],2);
    for(int b=a+1;b<14;b++){ if(EV[a]==EV[b]||EC[a]==EC[b])continue; bool hit=false; for(int i=0;i<NS&&!hit;i++)for(int j=0;j<NS;j++) if(X(curve[a][i],curve[a][i+1],curve[b][j],curve[b][j+1])){hit=true;break;} if(hit)crs++; }
    for(int c=0;c<9;c++) if(c!=EC[a]){ for(int i=0;i<=NS;i++){D d=hypot(curve[a][i].x-cx_[c],curve[a][i].y-cy_[c])-72; mind=min(mind,d); if(d<10){thr++;break;}} }
    for(int v=0;v<13;v++) if(v!=EV[a]){ for(int i=1;i<=NS;i++){R&r=vr[v];D d=max(max(r.l-curve[a][i].x,curve[a][i].x-r.r),max(r.t-curve[a][i].y,curve[a][i].y-r.b)); mind=min(mind,d); if(d<8){thr++;break;}} }
  }
  return crs*30000+thr*20000+dev;
}
int main(int argc,char**argv){
  mt19937 rng(argc>1?atoi(argv[1]):1); uniform_real_distribution<D> U(0,1);
  D best=1e18; string bs;
  for(int rs=0;rs<6;rs++){
    iota(vo,vo+13,0);iota(co,co+9,0);shuffle(vo,vo+13,rng);shuffle(co,co+9,rng);
    int c,t;D m;D cur=cost(c,t,m),T=20000;
    for(int it=0;it<40000;it++){
      int sv[13],sc[9];memcpy(sv,vo,sizeof sv);memcpy(sc,co,sizeof sc);
      int r=rng()%10;
      if(r<4){int a=rng()%13,b=rng()%13;swap(vo[a],vo[b]);}
      else if(r<6){int a=rng()%9,b=rng()%9;swap(co[a],co[b]);}
      else if(r<8){int a=rng()%13,b=rng()%13;int x=vo[a];if(a<b)for(int k=a;k<b;k++)vo[k]=vo[k+1];else for(int k=a;k>b;k--)vo[k]=vo[k-1];vo[b]=x;}
      else {int a=rng()%9,b=rng()%9;int x=co[a];if(a<b)for(int k=a;k<b;k++)co[k]=co[k+1];else for(int k=a;k>b;k--)co[k]=co[k-1];co[b]=x;}
      D n=cost(c,t,m);
      if(n<cur||U(rng)<exp((cur-n)/T))cur=n;else{memcpy(vo,sv,sizeof sv);memcpy(co,sc,sizeof sc);}
      T=max(30.0,T*0.9998);
    }
    cur=cost(c,t,m);fprintf(stderr,"rs %d cost %.0f cross %d thru %d mind %.1f\n",rs,cur,c,t,m);
    if(cur<best){best=cur;ostringstream o;o<<"V";for(int i=0;i<13;i++)o<<" "<<vo[i];o<<"\nC";for(int i=0;i<9;i++)o<<" "<<co[i];o<<"\ncost "<<cur<<" cross "<<c<<" thru "<<t<<" mind "<<m;bs=o.str();}
  }
  puts(bs.c_str());
}
