// CPU rasterizer for a stage of rounded cuboids and ellipsoids. Y up, camera on +Z.
#include <vector>
#include <cmath>
#include <algorithm>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float f)const{return {x*f,y*f,z*f};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V norm()const{return *this*(1.f/sqrtf(dot(*this)+1e-20f));}
 V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 float& operator[](int a){return (&x)[a];}
};
struct P{V xyz,n;};
struct Obj{V o,u,v,w,size,rgb;float r,emit;V rot(V p){return u*p.x+v*p.y+w*p.z;}};
struct Tri{P a,b,c;Obj* obj;};
struct Pix{V n;Obj*obj;};
static vector<Tri> ts;
static void make(Obj &o){
 V s=o.size*.5f;float m=min({s.x,s.y,s.z});
 V r=o.r<0?s:V{m,m,m}*max(.001f,o.r);V core=s-r;
 if(o.r>=0 && o.r<.05f){
 for(int k=0;k<3;k++)for(int sign:{1,-1}){
 int h=(k+1)%3,l=(k+2)%3; V n={};n[k]=sign;P p[4];
 for(int j=0;j<4;j++){V a=n;a[h]=j&1?1:-1;a[l]=j&2?1:-1;p[j]={o.o+o.rot(a*s),o.rot(n).norm()};}
 ts.push_back({p[0],p[1],p[3],&o});ts.push_back({p[0],p[2],p[3],&o});
 }return;}
 for(int k=0;k<3;k++)for(int sign:{1,-1}){
 int h=(k+1)%3,l=(k+2)%3;
 int d=o.emit<0?6:(o.r<0?3:(o.r<.05?1:2));
 P g[14][14];
 for(int i=0;i<2*d+2;i++)for(int j=0;j<2*d+2;j++){
 V n={},c={};n[k]=sign;c[k]=core[k]*sign;
 n[h]=float(i-d-(i>d))/d;n[l]=float(j-d-(j>d))/d;
 c[h]=core[h]*(i>d?1:-1);c[l]=core[l]*(j>d?1:-1);
 V q=n.norm(),pos=c+r*q;
 if(o.emit<0)pos.y+=(o.emit+2.f)*.052f*pos.x*pos.x/(s.x*s.x);
 g[i][j]={o.o+o.rot(pos),o.rot(V{q.x/r.x,q.y/r.y,q.z/r.z}.norm())};
 if(i&&j){
 auto a=g[i-1][j-1],b=g[i][j-1],cc=g[i][j],e=g[i-1][j];
 ts.push_back({a,b,cc,&o});ts.push_back({a,cc,e,&o});}
 }
 }
}
extern "C" void draw(int W,int H,unsigned char*out,Obj*objects,int count,V*args){
 V eye=args[0],target=args[1],light=args[2].norm(),tint=args[3],bg=args[4];
 float zoom=args[5].x*H,focus=args[5].y;
 V view=(eye-target).norm(),right=V{0,1,0}.cross(view).norm(),up=view.cross(right);
 V sx=V{0,1,0}.cross(light).norm(),sy=light.cross(sx);
 const int S=1024;float scale=S/args[6].x;
 auto shadow=[&](V a){return V{S*.5f+scale*a.dot(sx),S*.5f-scale*a.dot(sy),a.dot(light)};};
 vector<float> sm(S*S,-10000),z(W*H,-10000);
 vector<Pix> pixels(W*H);ts.clear();
 for(int i=0;i<count;i++)make(objects[i]);
 for(int pass=0;pass<2;pass++){
 int w=pass?W:S,h=pass?H:S;
 float *depth=pass?z.data():sm.data();
 auto project=[&](V a){
 if(!pass)return shadow(a);
 V b=a-eye;float inv=-1.f/view.dot(b);
 return V{W*.5f+zoom*right.dot(b)*inv,H*.5f-zoom*up.dot(b)*inv,inv};};
 for(auto &t:ts){
 if(!pass && t.obj->emit>0)continue;
 V a=project(t.a.xyz),b=project(t.b.xyz),c=project(t.c.xyz);
 if(pass && min({a.z,b.z,c.z})<0)continue;
 int x0=max(0,(int)min({a.x,b.x,c.x})),x1=min(w-1,(int)max({a.x,b.x,c.x}));
 int y0=max(0,(int)min({a.y,b.y,c.y})),y1=min(h-1,(int)max({a.y,b.y,c.y}));
 if(x0>x1||y0>y1)continue;
 V u=b-a,v=c-a;float area=u.x*v.y-v.x*u.y;if(fabsf(area)<1e-5)continue;
 float inv=1.f/area;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 float dx=x+.5f-a.x,dy=y+.5f-a.y;
 float i=(dx*v.y-dy*v.x)*inv,j=(u.x*dy-u.y*dx)*inv;
 if(i<-.00001||j<-.00001||i+j>1.00001)continue;
 float r=a.z+i*u.z+j*v.z;int ix=y*w+x;
 if(r<=depth[ix])continue;depth[ix]=r;
 if(pass)pixels[ix]={t.a.n*(1-i-j)+t.b.n*i+t.c.n*j,t.obj};
 }
 }
 }
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 int idx=y*W+x;auto p=pixels[idx];V col=bg;float fx=(x-W*.5f)/W,fy=(y-H*.5f)/H;float blur=0;
 float h=clamp(.65f+fy-view.y*.9f,0.f,1.f);
 col=bg*(1.f-h*h)+args[7]*(h*h);
 if(p.obj){
 V n=p.n.norm();float d=1.f/z[idx];V world=eye+(right*((x+.5f-W*.5f)/zoom)+up*((H*.5f-y-.5f)/zoom)-view)*d;
 V q=shadow(world+n*.014f);float lit=0;
 unsigned rnd=(idx*2654435761u);rnd^=rnd>>13;rnd*=2246822519u;
 int X=q.x+((rnd&255)/255.f-.5f)*1.28f,Y=q.y+(((rnd>>8)&255)/255.f-.5f)*1.28f;
 if(X>=5&&X<S-5&&Y>=5&&Y<S-5){
 for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++)lit+=sm[(Y+i*2)*S+X+j*2]<q.z+.027f?.04f:0;
 }else lit=1;
 float fr=1.f-max(0.f,n.dot(view));float ndl=n.dot(light);
 float rim=fr*fr*max(.0f,n.dot(V{.87f,.52f,-.5f}));
 V base=p.obj->rgb;
 float spec=max(.0f,(light+view).norm().dot(n));spec*=spec;spec*=spec;spec*=spec;spec*=spec;
 float ao=0;
 for(int k=0;k<8;k++){
 int dx=(k%3-1)*(W/110+1),dy=((k+1)/3-1)*(W/110+1);
 if(x+dx<0||x+dx>=W||y+dy<0||y+dy>=H)continue;
 float dz=z[idx+dx+W*dy]; if(dz>0){float gap=d-1.f/dz;if(gap>.036f&&gap<.36f)ao+=.027f*(1.f-gap/.36f);}
 }
 float grain=((rnd&255)/255.f-.5f)*.023f;
 base=base*(1.f-ao+grain);
 col=base*V{.57f+.13f*n.y,.57f+.14f*n.y,.68f+.14f*n.y}*args[6].y+V{6,4,10}
 +tint*(base*(lit*.59f*max(0.f,ndl+.19f))+V{9,7,6}*(spec*lit))+V{120,84,48}*rim;
 if(p.obj->emit<0){
 V a=world-p.obj->o;float X=a.dot(p.obj->u)/p.obj->u.dot(p.obj->u)*2/p.obj->size.x;
 float Y=(a.dot(p.obj->v)/p.obj->v.dot(p.obj->v)-(p.obj->emit+2)*.052f*X*X)*2/p.obj->size.y;
 col=V{68,22,44};
 if(p.obj->size.y>.065f&&p.obj->emit>-2.46f&&Y>.29f+.12f*X*X)col=V{255,240,217};
 if(p.obj->size.y>.092f&&Y<-.34f-X*X*.72f)col=V{230,93,107};
 }
 if(p.obj->emit>0)col=base*p.obj->emit;
 float fog=clamp((d-focus-1.f)*args[6].z,0.f,.85f);
 col=col*(1.f-fog)+args[7]*fog;
 blur=clamp((d-focus-1.4f)*.19f,0.f,1.f);
 
 }
 col=col*(1.025f-.38f*fx*fx-.35f*fy*fy);
 for(int i=0;i<3;i++)out[idx*4+i]=clamp(col[i],0.f,255.f);
 out[idx*4+3]=blur*255;
 }
}
