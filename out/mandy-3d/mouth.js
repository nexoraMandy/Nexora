// Her mouth, drawn as a mouth (29/12/2026): four lines of lips that do not shake (mouth.py), and behind them two rows of real teeth on their arches, the upper one fixed to her skull, the lower one to her jaw, a tongue, and the dark. Nothing in it is painted or taken from the picture:
// the picture model invented other teeth in every frame. The lamp comes in between her lips and throws their shadow on the teeth.
// Used by the face (mandy.js). Lengths in the mouth are millimetres, x to the right, y up, z to us, from the point where her lips meet at rest. mC: centre, angle and half width of the mouth; mL: the four lines; mA: that point (u v), one millimetre in u, how far the jaw is down; mG: tongue, open; mR: how her head is turned
export const TEETH = {edge: -2.4, back: 4.2, up: [28.5, 39.], low: [26.5, 36.], over: .9};                    // how far under the lips' meeting place the upper teeth end, how far behind it they stand, their arches (half width, depth), how much they cover the lower ones when she bites
export const PIN = `uniform vec4 mP;vec2 pin(vec2 u){if(mK<=0.)return u;vec2 q=(u-mC.xy)/mA.z;q.y-=mP.w;float c=cos(mC.z),s=sin(mC.z);vec2 a=vec2(c*q.x+s*q.y,-s*q.x+c*q.y);float r=length(a/vec2(40.,a.y>0.?15.5:27.)),w=smoothstep(1.,.44,r);if(w<=0.)return u;
 float e=mP.z*w,ce=cos(e),se=sin(e);a=vec2(ce*a.x-se*a.y,se*a.x+ce*a.y)*mix(vec2(1.),mP.xy,w);return mC.xy+mA.z*(vec2(c*a.x-s*a.y,s*a.x+c*a.y)+vec2(0.,mP.w*(1.-w)));}`;
export const SIZE = {x: .84, y: .80, talk: .40, turn: .5, up: 0, hw: 22.7};                    // across, up; how much of the widening of a word is left; how much of the slant is taken out; millimetres higher; half the width of her mouth at rest, in the picture
export const MOUTH = `uniform sampler2D mL;uniform vec4 mC,mA;uniform vec2 mG;uniform mat3 mR;uniform float mK;
const float HW_=1.5707963;
// PIN: how large her mouth is on her face. The picture model gives her a mouth as wide as the one of the photograph, and wider still on every S and E; under the hat, between the hair and the shadow, less of her face is seen, and it was too large (the owner, 29/12/2026). Here it is drawn in, with the skin round it, which gives way little by little up to the nose, the chin and the cheeks.
// mP: one over the scale, across and up; how far it is turned back from the smirk; how far it goes up (mm)
${PIN}
// a point of the picture → where it is in her mouth (x: -1…1 from corner to corner, y in half widths)
vec2 mq(vec2 u){vec2 q=u-mC.xy;float c=cos(mC.z),s=sin(mC.z);return vec2(c*q.x+s*q.y,-s*q.x+c*q.y)/mC.w;}
// the four lines at x: outside above, inside above, inside below, outside below
vec4 lines(float x){float f=clamp((asin(clamp(x,-1.,1.))/HW_*.5+.5)*24.,0.,24.),i=min(floor(f),23.);f-=i;int j=int(i);vec4 p0=texelFetch(mL,ivec2(max(j-1,0),0),0),p1=texelFetch(mL,ivec2(j,0),0),p2=texelFetch(mL,ivec2(j+1,0),0),p3=texelFetch(mL,ivec2(min(j+2,24),0),0);
 vec4 y=p1+.5*f*(p2-p0+f*(2.*p0-5.*p1+4.*p2-p3+f*(3.*(p1-p2)+p3-p0)));float m=.5*(y.y+y.z);if(y.y<y.z){y.y=m;y.z=m;}float c_=smoothstep(.30,.97,abs(x));y.w=mix(y.w,y.z,.24*c_);y.x=mix(y.x,y.y,.12*c_);return y;}          // towards the corners a lip gets thin before it ends
// the teeth from the middle outwards: how wide, how much shorter than the first, how round their corners are (towards the middle, away from it), how pointed
void tooth(float s,bool low,out float t,out float w,out float drop,out float tall,out float id){float a=abs(s),e=0.;int k=0;
 float W0[7]=float[7](8.5,6.6,7.6,7.0,6.7,10.,10.),W1[7]=float[7](5.4,6.0,6.9,7.1,7.2,11.,11.);
 for(k=0;k<6;k++){w=low?W1[k]:W0[k];if(a<e+w)break;e+=w;}t=clamp((a-e)/w*2.-1.,-1.,1.);id=float(k)+(s<0.?.5:0.)+(low?20.:0.);float o=abs(t),p=t>0.?1.:0.;
 if(!low){if(k==0){drop=mix(.55,1.05,p)*pow(o,mix(9.,6.,p));tall=10.4;}else if(k==1){drop=.95+mix(.8,1.5,p)*pow(o,mix(5.,4.,p));tall=9.3;}else if(k==2){drop=.05+2.3*pow(o,1.55);tall=10.8;}else{drop=1.0+1.9*pow(o,1.9);tall=8.6;}}
 else{if(k<2){drop=.10+.45*pow(o,8.)+.12*h1(id);tall=9.;}else if(k==2){drop=-.15+1.5*pow(o,1.6);tall=10.2;}else{drop=.9+1.7*pow(o,1.9);tall=8.2;}}}
// how much of the opening between her lips a ray crosses at p (mm, on the plane of the lips): 0 under a lip. b: how soft, in mm
float slot(vec2 p,float b){vec2 q=mq(mA.xy+p*mA.z);if(abs(q.x)>=1.)return 0.;vec4 y=lines(q.x);float k=mC.w/mA.z;return smoothstep(-.35*b,b,(y.y-q.y)*k)*smoothstep(-.6*b,.8*b,(q.y-y.z)*k);}
// one row: where the ray o + s d meets the arch, seen from her head → its colour in this light; a: how much of this point it is
vec4 row(vec3 o,vec3 d,vec3 P,vec3 V,bool low,float jaw,float pm,vec3 l,float w_,vec3 amb,vec3 pq,float lowl){
 vec2 A=low?vec2(${TEETH.low[0].toFixed(1)},${TEETH.low[1].toFixed(1)}):vec2(${TEETH.up[0].toFixed(1)},${TEETH.up[1].toFixed(1)});float z0=-${TEETH.back.toFixed(1)}-A.y-(low?2.2+.20*jaw:0.),lx=low?.22*sin(o.x*.9):0.;vec3 c=vec3(o.x,0.,o.z-z0);
 float a=d.x*d.x/(A.x*A.x)+d.z*d.z/(A.y*A.y),b=c.x*d.x/(A.x*A.x)+c.z*d.z/(A.y*A.y),e=c.x*c.x/(A.x*A.x)+c.z*c.z/(A.y*A.y)-1.,D=b*b-a*e;if(D<0.)return vec4(0.);float s=(-b-sqrt(D))/a;vec3 h=o+d*s;if(h.z<z0+4.)return vec4(0.);
 float th=asin(clamp(h.x/A.x,-1.,1.)),S=A.x*th+(A.y*A.y-A.x*A.x)/(2.*A.x)*(th*.5-.25*sin(2.*th));          // how far along the arch
 float y0=low?${(TEETH.edge + TEETH.over).toFixed(2)}-jaw*(1.+.006*h.z):${TEETH.edge.toFixed(2)}+.012*(h.z+${TEETH.back.toFixed(1)}),t,w,dr,tall,id;tooth(S,low,t,w,dr,tall,id);float sd=S<0.?-1.:1.,v=low?y0-h.y:h.y-y0,edge=v-dr;          // v: millimetres from the biting edge
 float k=smoothstep(-pm*.7,pm*.7,edge);if(k<=0.)return vec4(0.);
 vec3 na=normalize(vec3(h.x/(A.x*A.x),0.,(h.z-z0)/(A.y*A.y))),ta=normalize(cross(vec3(0,1,0),na));float up=low?-1.:1.,r=h1(id*3.7),o_=abs(t);
 vec3 n=normalize(na+ta*sd*(.24*t+.80*t*o_*o_*o_)+ta*.10*(r-.5)+vec3(0,1,0)*up*(.055*(v-5.2)-.55*exp(-max(edge,0.)/.45)));
 float gum=tall+(low?0.:.9)-1.9*(1.-t*t)*.0-1.5*t*t*.6,g=smoothstep(gum-.25,gum+.25,v);
 float gap=(1.-o_)*w*.5,open_=.055+.20*exp(-max(v-dr*.6,0.)/1.1),cr=exp(-pow(gap/(open_+pm*.35),2.));          // between two teeth: a thin line, wider at the edge
 float tone=.93+.12*(r-.5)+.05*h1(id*9.1);vec3 E=vec3(.545,.520,.455)*tone*(low?.70:1.)*mix(1.,.86,smoothstep(3.,9.,v))*mix(1.,.80,smoothstep(1.4,.0,edge))*(1.-.34*smoothstep(.6,3.4,abs(id-20.*step(19.,id))));E*=.66;E*=1.-.34*cr;E=mix(E,vec3(.105,.052,.044),g);
 // the light: only what comes in between her lips. The nearer the lip and the deeper the tooth, the less
 vec3 lh=l*mR,ph=pq*mR,wn=normalize(mR*n);float dp=-h.z;vec2 at_=h.xy+vec2(0.);vec3 hw=mR*h;float bl=.9+dp*.12,kq=slot(hw.xy+l.xy/max(.35,l.z)*max(0.,-hw.z-.9)+vec2(0.,1.1),bl),sky=slot(hw.xy+vec2(0.,.7),2.6+dp*.16);
 float away=exp(-max(0.,dp-${TEETH.back.toFixed(1)})/19.);vec3 q=E*(kC*w_*kq*pow(clamp((dot(wn,l)+.18)/1.18,0.,1.),1.15)+(amb*1.7+kC*w_*.085+lowl*pC*max(0.,dot(wn,pq)+.15))*sky)*mix(.10,1.,away);
 float fr=(.022+.35*pow(1.-max(dot(wn,V),0.),4.))*(1.-.92*smoothstep(.70,.97,o_));q+=mirror(P,reflect(-V,wn),.24)*fr*(1.-g*.5)*(1.-.8*cr)*sky*away*(low?.12:1.)*smoothstep(.0,.9,edge);return vec4(q,k);}
// → what is seen between her lips
vec3 inside(vec2 u,vec3 P,vec3 V){float pm=length(fwidth(u))/mA.z*.75;vec2 p=(u-mA.xy)/mA.z;vec3 o=vec3(p,0.)*mR,d=-V*mR,l=normalize(kP-P),pq=pP-P;float pd=dot(pq,pq);pq/=sqrt(pd);          // v*m: turned back into her head
 float w_=smoothstep(c0,c1,dot(-l,kD))*gobo(P)*(1.-hK*brim(P,l))*shadow(P+vec3(0.,0.,.06))*hS,lowl=1./(1.+pd*.05);vec3 amb=mix(aB,aT,.4);float jaw=mA.w;
 vec3 c=vec3(.0016,.0011,.0009);
 // the tongue: it lies in the lower jaw, and its tip goes up to the teeth on L, T, D, N
 {vec3 C=vec3(0.,${(TEETH.edge + TEETH.over).toFixed(2)}-jaw-4.6+mG.x*(2.6+.75*jaw),-34.+3.*mG.x),R_=vec3(19.,8.5+2.*mG.x,23.),a=(o-C)/R_,b=d/R_;float A=dot(b,b),B=dot(a,b),D=B*B-A*(dot(a,a)-1.);if(D>0.){vec3 h=o+d*((-B-sqrt(D))/A);vec3 n=normalize((h-C)/(R_*R_));n=normalize(n+vec3(-.35*h.x*exp(-h.x*h.x/3.),0.,0.)+(vec3(vn(h*1.9),vn(h*1.9+7.),.5)-.5)*.16);
  vec3 wn=normalize(mR*n),hw=mR*h;float kq=slot(hw.xy+l.xy/max(.35,l.z)*(-hw.z),2.6),sky=slot(hw.xy,5.),aw=exp(-max(0.,-h.z-9.)/19.);vec3 E=vec3(.42,.20,.165);vec3 q=E*(kC*w_*kq*max(0.,dot(wn,l)*.85+.15)+(amb*1.6+kC*w_*.075+lowl*pC*max(0.,dot(wn,pq)+.2))*sky)*aw;q+=mirror(P,reflect(-V,wn),.45)*(.006+.03*pow(1.-max(dot(wn,V),0.),4.))*sky*aw;c=mix(c,q,smoothstep(0.,.10,D/A/(1.+D/A)+.0));}}
 vec4 r=row(o,d,P,V,true,jaw,pm,l,w_,amb,pq,lowl);c=mix(c,r.rgb,r.a);r=row(o,d,P,V,false,jaw,pm,l,w_,amb,pq,lowl);c=mix(c,r.rgb,r.a);
 return mix(c,flesh(c*1.02),.72);}
// her lips at this point: x how much of it is lip, y how much is the opening, z where between the outer edge (0) and the inner one (1), w: 1 the upper, -1 the lower
vec4 lips(vec2 q,vec4 y,float px){float e=px*.75+.006,f=px*.75+.030,x=smoothstep(1.,.93,abs(q.x)),hole=smoothstep(-e,e,y.y-q.y)*smoothstep(-e,e,q.y-y.z)*smoothstep(.0,.030,y.y-y.z)*smoothstep(1.,.985,abs(q.x)),all=smoothstep(-f*.4,f*1.6,y.x-q.y)*smoothstep(-f*.4,f*1.9,q.y-y.w)*x;float up=q.y>.5*(y.y+y.z)?1.:-1.;
 float t=up>0.?(y.x-q.y)/max(y.x-y.y,.004):(q.y-y.w)/max(y.z-y.w,.004);return vec4(all*(1.-hole),hole*all,clamp(t,0.,1.),up);}
// the picture has lips of its own, painted a hair to one side or the other of these lines: the skin next to them is read a little further out
vec2 beside(vec2 u){vec2 q=mq(u);if(abs(q.x)>1.16||abs(q.y)>1.8)return u;float x=clamp(q.x,-.995,.995);vec4 y=lines(x);float up=q.y>.5*(y.y+y.z)?1.:-1.,d=(up>0.?q.y-y.x:y.w-q.y)*mC.w,ex=max(0.,abs(q.x)-1.)*mC.w;if(ex>0.)d=length(vec2(max(d,0.),ex));const float B=.0084,Z=.0270;if(d<-.0040||d>Z)return u;float n=d<0.?B-d:B+d*(Z-B)/Z-d;
 vec2 g=normalize(vec2(max(0.,abs(q.x)-.93)*sign(q.x)*3.,up*.6+1e-4));float c=cos(mC.z),s=sin(mC.z);return u+vec2(c*g.x-s*g.y,s*g.x+c*g.y)*n;}
`;
