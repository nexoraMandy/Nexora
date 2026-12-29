// Her eye, drawn as an eye: a ball between the lids, a dome of water on it, and the iris lying behind that dome, so that it moves against its rim when the camera or the eye moves. Nothing in it is painted: the spark is the window of the lamp, seen in the dome.
// Used by the face (mandy.js). Lengths: q counts in radii of the iris (5,9 mm); a point of the picture is u (0…1). ir = where the iris is (globe.py), lP2 = the lines of the lids (lash.py), eN = where each eye looks
export const WET = {lower: [.0036, .0080], upper: [.0028, .0018], ball: 2.05};                    // how far inside the lines of her lids the wet of the eye begins (middle, and more at the corners), measured on ten poses
export const EYE = `uniform vec2 lP2[92];uniform vec3 eN[2];
float lidY(int o,float x){for(int i=0;i<12;i++){vec2 a=lP2[o+i],b=lP2[o+i+1];float h=b.x-a.x,t=(x-a.x)/h;if(t>=0.&&t<=1.){vec2 p=lP2[o+max(i-1,0)],n=lP2[o+min(i+2,12)];float ma=(b.y-p.y)/(b.x-p.x)*h,mb=(n.y-a.y)/(n.x-a.x)*h,t2=t*t,t3=t2*t;return a.y*(2.*t3-3.*t2+1.)+ma*(t3-2.*t2+t)+b.y*(3.*t2-2.*t3)+mb*(t3-t2);}}return -9.;}
// the threads of the iris, how high they stand: they run out from the pupil, never quite straight, and part round small holes; a crown stands a sixth of the way out
float crown(float a){return .60+.050*(vn(vec3(cos(a)*3.1,sin(a)*3.1,4.))-.5)*2.+.030*(vn(vec3(cos(a)*9.,sin(a)*9.,9.))-.5)*2.;}
float thread(vec2 q,float d,float e,float fine){float a=atan(q.y,q.x);a+=.16*(vn(vec3(q*3.2,e*9.+1.))-.5)+.05*(vn(vec3(q*9.,e*9.+5.))-.5);vec2 c=vec2(cos(a),sin(a));float k=crown(a),z=smoothstep(k-.05,k+.06,d);
 float f=vn(vec3(c*8.,d*1.1+e*5.)),g=vn(vec3(c*19.,d*1.9+e*3.)),h=vn(vec3(c*44.,d*2.6+e*7.));f=1.-abs(2.*f-1.);g=1.-abs(2.*g-1.);float o=f*.42+g*.38+h*.30*fine;
 float hole=smoothstep(.60,.86,vn(vec3(c*6.2,d*4.6+e*11.)))*smoothstep(k+.02,k+.12,d)*smoothstep(.97,.82,d);
 return mix(.30+.45*h*fine+.20*g,o,z)-.26*hole+.34*exp(-pow((d-k)/.045,2.));}
// the lamp as a window with slats: p, how far a mirror looks past the middle of the lamp
float pane(vec2 p,vec2 s,float r,float b,float slats){vec2 q=abs(p)-s+r;float d=length(max(q,0.))+min(max(q.x,q.y),0.)-r,k=smoothstep(b,-b,d);float y=p.y/s.y*1.75+.5,l=abs(fract(y)-.5);return k*mix(1.,smoothstep(.06,.16+b*3.,.5-l),slats);}
// a flame held before her, in the same water (kF, area.js): small, tall, pointed
float wick(vec2 p,float b){vec2 q=p/vec2(.050,.150);q.x/=mix(1.,.30,smoothstep(-.6,1.,q.y));return smoothstep(1.+b*6.,1.-b*6.,length(q));}
// how much darker the skin just round the eye is: the wet corner at the nose, which the picture holds too bright, and the soft line the lower lashes draw on their lid
float socket(vec2 u){float k=1.;for(int e=0;e<2;e++){if(ir[e].w<=0.)continue;int o=e*46;float n=lP2[o].x,t=lP2[o+12].x,s=(u.x-n)/(t-n);if(s<=-.05||s>=1.05)continue;float x=clamp(u.x,min(n,t)+.0005,max(n,t)-.0005),yu=lidY(o,x),yl=lidY(o+13,x);
  k*=1.-.48*smoothstep(.20,.10,s)*smoothstep(-.002,.003,u.y-yl)*smoothstep(-.002,.003,yu-u.y);k*=1.-.75*smoothstep(-.0065,-.0030,u.y-yu)*smoothstep(.0045,.0005,u.y-yu)*smoothstep(.0,.08,s)*smoothstep(.75,.45,s);float y=(u.y-yl+.0004)/mix(.0032,.0050,s);k*=1.-mix(.10,.42,smoothstep(.10,.75,s))*exp(-y*y)*smoothstep(-.05,.10,s)*smoothstep(1.05,.92,s);}return k;}
// → rgb: the eye in this light; a: how much of this point it is
vec4 eyeball(vec2 u,vec3 P,vec3 V,vec3 iris,float pu,out vec3 over){over=vec3(0);
 for(int e=0;e<2;e++){if(ir[e].w<=0.)continue;int o=e*46;float n=lP2[o].x,t=lP2[o+12].x,s=(u.x-n)/(t-n);if(s<=.01||s>=.99)continue;float cn=abs(2.*s-1.16)/1.16,yu=lidY(o,u.x),yl=lidY(o+13,u.x),op=yu-yl;if(op<.004)continue;
  float mu=min(.30*op,${WET.upper[0]}+${WET.upper[1]}*cn*cn),ml=min(.34*op,${WET.lower[0]}+${WET.lower[1]}*cn*cn),dU=yu-mu-u.y,dL=u.y-yl-ml;if(dU<-.004||dL<-.004)continue;
  float R=ir[e].z,px=length(fwidth(u))/R*.7;vec2 q=(u-ir[e].xy)/R;float d=length(q);vec3 n0=eN[e],T=normalize(cross(vec3(0,1,0),n0)),B=cross(n0,T);
  vec3 nb=normalize(vec3(n0.xy+q/${WET.ball},sqrt(max(.08,1.-dot(q,q)/${(WET.ball ** 2).toFixed(3)}))*n0.z)),nd=normalize(vec3(q*.756,sqrt(max(.05,1.-.571*min(1.6,d*d)))));nd=normalize(T*nd.x+B*nd.y+n0*nd.z);float dome=smoothstep(1.10,.92,d);vec3 N=normalize(mix(nb,nd,dome));
  // the light that gets here, and what the lids and the lashes keep of it
  vec3 l=normalize(kP-P);float w=smoothstep(c0,c1,dot(-l,kD))*gobo(P)*(1.-hK*brim(P,l))*shadow(P+nb*.05)*hS;float hair=.5+.5*sin(s*96.+3.*vn(vec3(s*17.,float(e),0.)));
  float shU=(1.-.92*exp(-pow(max(0.,dU)/(.0062*(.80+.38*hair*smoothstep(.02,.0,dU))),1.2)))*(1.-.28*exp(-max(0.,dU)/.022)),shL=1.-.42*exp(-max(0.,dL)/.0042),shC=smoothstep(.02,.34,s)*smoothstep(1.,.70,s);float ao=shU*shL*mix(.34,1.,shC);
  vec3 amb=mix(aB,aT,nb.y*.5+.5);vec3 pq=pP-P;float pd=dot(pq,pq);pq/=sqrt(pd);vec3 low=pC/(1.+pd*.05)*(pS>0.?mix(1.,shadow(P+nb*.05),pS):1.),sd=sC*stopS(P+nb*.05);
  // the white: a ball, a little grey, darker towards its rim and under the lid; threads of blood so faint that they are only shade
  float v1=1.-abs(2.*vn(vec3(q*2.6+7.*vn(vec3(q*1.7,float(e)*3.)),float(e)*5.))-1.),vein=smoothstep(.955,.995,v1)*smoothstep(1.25,1.9,d)*smoothstep(.02,.006,px);vec3 As=vec3(.425,.455,.500)*(1.-.16*vein)*mix(.62,1.,smoothstep(.98,1.20,d));
  vec3 cs=As*(kC*w*pow(clamp((dot(nb,l)+.28)/1.28,0.,1.),1.25)+low*max(0.,dot(nb,pq))+amb+sd*max(0.,dot(nb,sD)+.15))*ao;
  // through the dome: the ray bends and lands on the iris a little nearer the middle; from the side the iris slides behind its rim
  vec3 ve=vec3(dot(V,T),dot(V,B),dot(V,n0)),ne=vec3(q*.756,sqrt(max(.05,1.-.571*min(1.,d*d)))),r=refract(-ve,normalize(ne),.7485),le=vec3(dot(l,T),dot(l,B),dot(l,n0));float deep=.10+.44*max(0.,1.-d*d);vec2 i=q+r.xy/max(.3,-r.z)*deep;float di=length(i);
  float fine=smoothstep(.030,.012,px),h0=thread(i,di,float(e),fine),st=.012+px*.5;vec2 gr=vec2(thread(i+vec2(st,0.),length(i+vec2(st,0.)),float(e),fine)-h0,thread(i+vec2(0.,st),length(i+vec2(0.,st)),float(e),fine)-h0)/st;
  vec3 li=-refract(-le,vec3(0,0,1),.7485),ni=normalize(vec3(-gr*.085,1.));vec2 in_=i+li.xy/max(.35,li.z)*.46;float lit=smoothstep(1.14,.80,length(in_)),burn=exp(-dot(i+li.xy*.95,i+li.xy*.95)/.30);          // the rim keeps the light from the near side, and the dome gathers it on the far one
  float ed=pu*.90+.010*(vn(vec3(normalize(i+1e-4)*5.,2.))-.5),pup=smoothstep(ed-.016-px,ed+.022+px,di),rim=smoothstep(1.00,.78,di),k=crown(atan(i.y,i.x));
  vec3 Ai=iris*mix(vec3(1.25,1.08,.90),vec3(1.),smoothstep(k-.08,k+.10,di))*(.10+1.55*pow(clamp(h0,0.,1.),1.55))*mix(.13,1.,rim)*pup*(1.-.55*exp(-pow((di-ed)/.05,2.)));
  vec3 ci=Ai*(kC*w*max(0.,dot(ni,li))*lit*(.62+2.3*burn)+low*.7+amb*1.2+sd*.10)*mix(ao,1.,.25);
  vec3 c=mix(cs,ci,smoothstep(1.055+px,.925-px,d));
  // what the wet surface mirrors: the window of the lamp, the glow of the desk below, and a breath of the room, cut off by the lashes
  vec3 hv=normalize(l+V);vec2 qh=vec2(dot(hv,T),dot(hv,B))/.756;float slip=clamp(qh.y+.10-(lidY(o,clamp(ir[e].x+qh.x*R,min(n,t)+.004,max(n,t)-.004))-mu-ir[e].y)/R,0.,.42);vec2 qs=q+vec2(0.,slip);vec3 ns=vec3(qs*.756,sqrt(max(.05,1.-.571*min(1.6,dot(qs,qs)))));ns=normalize(mix(nb,normalize(T*ns.x+B*ns.y+n0*ns.z),dome));vec3 M=reflect(-V,ns),tx=normalize(cross(vec3(0,1,0),l)),ty=cross(l,tx);float cut=smoothstep(.0004,.0062,dU)*smoothstep(-.0004,.0016,dL),b=.030+px*1.6;vec2 p=vec2(dot(M,tx),dot(M,ty))/max(.15,dot(M,l));float on=step(.15,dot(M,l));
  over+=kC*mix(.30,1.,w)*(kF>0.?wick(p,b)*.8:pane(p,vec2(.195,.230)*(1.-.45*slip),.045,b,smoothstep(.050,.018,px)*.85))*on*cut*2.1*mix(.30,1.,dome);
  {vec3 a=normalize(cross(vec3(0,1,0),pq)),f=cross(pq,a);vec2 z=vec2(dot(M,a),dot(M,f))/max(.2,dot(M,pq));over+=(1.-.8*rK)*low*exp(-dot(z/vec2(.42,.20),z/vec2(.42,.20)))*step(.2,dot(M,pq))*.35*cut*dome;}
  float F=.022+.55*pow(1.-max(0.,dot(N,V)),4.);over+=F*cut*(kC*.10*w*smoothstep(-.25,.75,M.y)+amb*2.)*ao*(1.-rK);if(rK>0.)over+=(F*1.1+.003)*cut*ao*pale(min(roomAt(P,M,.05),vec3(5.)))*(1.-brim(P,M))*mix(.45,1.,dome)*rK;          // the room, small and bent; of the neon nothing: her eyes are dark and cold
  // the tear along the lower lid: a thin round line of water, brightest where it turns the lamp towards us
  float x=nb.x-hv.x,tear=exp(-pow((dL-.0006)/(.0010+px*R*.5),2.));over+=kC*w*tear*(.10+.80*exp(-x*x/.030))*(.55+.45*vn(vec3(s*60.,float(e)*4.,1.)))*shC*.75;
  float m=smoothstep(-.0010,.0011,dL)*smoothstep(-.0012,.0020,dU)*smoothstep(.07,.15,s)*smoothstep(.985,.95,s);over*=m;return vec4(c,m);}
 return vec4(0);}
`;
