// Her office at night, for what mirrors it: leather, lips, horn, brass, porcelain, the glass of the watch. It is built round the lights that are already on her: the lamp is a tall window with its blinds, the red one a neon sign,
// the warm one at the other side the glass of the door, the glow from below the papers on the desk. When a light moves or goes out, so does what is mirrored of it.
// It is drawn once into the six sides of a box round her head and blurred for every roughness (PMREMGenerator); all of it is light, nothing in it is lit by anything. room() makes it, L.rK (lights({rm})) is how much of it is seen.
import {T, L, NOISE, R, v3, ROOM, cvs, ctex} from './gfx.js';
export const AT = [0, -1.2, 1.2];                                            // where the box stands: between her face and her hands
const VS = 'varying vec3 w;varying vec2 v;void main(){v=uv;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}';
const paint = (u, fs) => new T.ShaderMaterial({uniforms: u, side: T.DoubleSide, vertexShader: VS, fragmentShader: NOISE + 'varying vec3 w;varying vec2 v;' + fs});
const flat = (w, h, m, g) => { const o = new T.Mesh(new T.PlaneGeometry(w, h), m); g.add(o); return o; };
export function room() {
  const S = new T.Scene(), c3 = () => ({value: v3(0, 0, 0)}), U = {win: c3(), neo: c3(), dor: c3(), dsk: c3(), dp: c3(), wp: c3()};
  // the walls (120 by 140, one unit is 2.9 cm), floor and ceiling: brick painted dark, a dado of wood, the cabinets with their brass handles behind her, the board with its strings at her left. What light they have comes from the four things that shine
  const box = new T.Mesh(new T.BoxGeometry(124, 92, 140), paint(U, `uniform vec3 win,neo,dor,dsk,dp,wp;
   float line(vec2 p,vec2 a,vec2 b,float r){vec2 d=b-a;float t=clamp(dot(p-a,d)/dot(d,d),0.,1.);return smoothstep(r,r*.4,length(p-a-d*t));}
   void main(){vec3 n=vec3(0);vec2 q;float back=step(w.z,-44.9),left=step(w.x,-61.9),right=step(61.9,w.x),fl=step(w.y,-41.9),ce=step(49.9,w.y);
    if(back>.5||w.z>94.9){q=w.xy;n.z=back>.5?1.:-1.;}else if(left+right>.5){q=w.zy;n.x=left>.5?1.:-1.;}else{q=w.xz;n.y=fl>.5?1.:-1.;}
    float A=.055,wood=0.;
    if(fl<.5&&ce<.5){vec2 b=q*vec2(.16,.42);float r=floor(b.y);b.x+=.5*mod(r,2.);vec2 f=fract(b);float e=smoothstep(.0,.06,f.x)*smoothstep(1.,.94,f.x)*smoothstep(.0,.13,f.y)*smoothstep(1.,.87,f.y);A*=mix(.45,.75+.6*h2(floor(b)+vec2(r,0.)),e);wood=step(w.y,-14.);if(wood>.5)A=.030*(.6+.8*vn(vec3(q.x*.3,q.y*.06,2.)))*(1.-.7*step(.93,fract(q.x*.07)));A*=1.-.6*step(abs(w.y+14.),.5);}
    if(fl>.5)A=.030*(.5+vn(vec3(q*.12,3.)))*(1.-.6*step(.94,fract(q.x*.13)));if(ce>.5)A=.050;
    // cabinets: three stacks of drawers, a card and a handle on each
    float brass=0.,card=0.;if(back>.5){vec2 c=vec2((q.x+50.)/17.,(q.y+42.)/11.5);if(c.x>0.&&c.x<2.96&&c.y<5.){vec2 f=fract(c);A=.045*(1.-.75*max(step(f.x,.03),step(f.y,.045)))*(.8+.4*h2(floor(c)));card=step(abs(f.x-.5),.13)*step(abs(f.y-.66),.09);brass=smoothstep(.02,.0,abs(f.y-.36))*step(abs(f.x-.5),.15);}
     vec2 g=(q-vec2(27.,17.))/vec2(17.,12.);if(max(abs(g.x),abs(g.y))<1.)A=.085*(.8+.4*vn(vec3(q*1.3,1.)));}
    float paper=0.,red=0.;if(left>.5){vec2 g=(q-vec2(6.,14.))/vec2(26.,16.);if(max(abs(g.x),abs(g.y))<1.){A=.10*(.8+.4*vn(vec3(q*1.1,1.)));for(int i=0;i<9;i++){float k=float(i);vec2 o=vec2(h2(vec2(k,3.))-.5,h2(vec2(k,8.))-.5)*vec2(42.,23.)+vec2(6.,14.),d=abs(q-o);paper=max(paper,step(d.x,2.1+h2(vec2(k,1.)))*step(d.y,2.6));vec2 o2=vec2(h2(vec2(k+1.,3.))-.5,h2(vec2(k+1.,8.))-.5)*vec2(42.,23.)+vec2(6.,14.);red=max(red,line(q,o,o2,.32));}}}
    A=mix(A,.42,max(paper,card));
    // the four lights on them; the one of the window comes through its slats and lies in stripes on the wall behind her
    vec3 c=vec3(0);vec3 a=wp-w;float d2=dot(a,a);a/=sqrt(d2);vec3 fwd=normalize(-wp);vec3 sx=normalize(cross(vec3(0,1,0),fwd)),sy=cross(fwd,sx);vec3 k=w-wp;float z=dot(k,fwd);vec2 s=vec2(dot(k,sx),dot(k,sy))/max(z,1.);float in_=smoothstep(.62,.50,abs(s.x+.05))*smoothstep(.62,.45,abs(s.y))*step(0.,z);float sl=smoothstep(.30,.42,abs(fract(s.y*13.)-.5));
    c+=win*A*max(0.,dot(n,a))*(in_*sl*.19+.009);
    c+=neo*A*400.*max(0.,dot(n,normalize(dp-w)))/(300.+dot(dp-w,dp-w));vec3 e=dsk*vec3(1.);vec3 dl=vec3(3.,-15.,14.)-w;c+=e*A*150.*max(0.,dot(n,normalize(dl)))/(260.+dot(dl,dl));
    c+=vec3(.9,.62,.30)*brass*dot(win,vec3(.3))*.03+vec3(.35,.012,.015)*red*dot(win,vec3(.3))*.04;gl_FragColor=vec4(c,1.);}`));
  box.position.set(0, 4, 25); S.add(box);
  // the window: the light of the street behind the slats, cut by its frame
  const W_ = flat(26, 36, paint(U, `uniform vec3 win;void main(){float n=11.,y=v.y*n,s=abs(fract(y)-.5);float o=smoothstep(.40,.30,s)*step(abs(v.x-.5),.46)*step(abs(v.y-.5),.47)*smoothstep(.012,.02,abs(v.x-.5));float cord=smoothstep(.004,.008,abs(v.x-.24))*smoothstep(.004,.008,abs(v.x-.76));gl_FragColor=vec4(win*(o*cord*mix(1.15,.75,v.y)+.012),1.);}`), S);
  // the neon: a sign on its board, seen from behind her shoulder
  const N_ = flat(20, 11, paint(U, `uniform vec3 neo;float bx(vec2 p,vec2 s,float r){vec2 q=abs(p)-s+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}void main(){vec2 p=(v-.5)*vec2(20.,11.);float d=abs(bx(p,vec2(8.6,4.3),1.6)),l=9.;for(int i=0;i<5;i++){float x=p.x+5.2-float(i)*2.6;l=min(l,abs(length(max(abs(vec2(x,p.y))-vec2(.5,1.4),0.))-.45));}float g=smoothstep(.34,.18,min(d,l));gl_FragColor=vec4(neo*(g*7.+.55*exp(-min(d,l)*.9)),1.);}`), S);
  // the door: a pane of ground glass, a corridor behind it, a name on it
  const D_ = flat(17, 34, paint(U, `uniform vec3 dor;void main(){vec2 p=(v-.5)*vec2(17.,34.);float k=smoothstep(7.4,7.0,abs(p.x))*smoothstep(15.6,15.2,abs(p.y));float t=step(abs(p.y-4.),1.0)*step(abs(p.x),5.)*step(.35,h2(vec2(floor(p.x*2.2),floor(p.y*1.5))));gl_FragColor=vec4(dor*k*(.55+.6*vn(vec3(p*.18,5.)))*(1.-.75*t)*smoothstep(-17.,2.,p.y),1.);}`), S);
  // the desk: lacquer, the papers of the case under a small lamp, a folder, a glass; the lamp itself
  const K_ = flat(84, 44, paint(U, `uniform vec3 dsk;void sheet(inout vec3 A,vec2 p,vec2 o,float a,vec2 s,vec3 c,float ln){vec2 q=mat2(cos(a),-sin(a),sin(a),cos(a))*(p-o);if(abs(q.x)<s.x&&abs(q.y)<s.y){float t=ln*step(.5,fract(q.y*1.7))*step(abs(q.x),s.x*.8)*step(.25,h2(vec2(floor(q.x*2.5),floor(q.y*1.7))));A=c*(1.-.75*t);}}
   void main(){vec2 p=vec2(w.x,w.z);vec3 A=vec3(.020,.013,.009)*(.6+.8*vn(vec3(p.x*.08,p.y*.7,1.)));sheet(A,p,vec2(-11.,16.),.32,vec2(6.8,8.6),vec3(.30,.22,.13),0.);sheet(A,p,vec2(-9.6,15.),.24,vec2(5.2,7.2),vec3(.80,.72,.58),1.);sheet(A,p,vec2(2.6,13.4),-.10,vec2(5.2,7.2),vec3(.84,.77,.62),1.);sheet(A,p,vec2(8.4,17.),-.42,vec2(5.2,7.2),vec3(.72,.64,.50),1.);sheet(A,p,vec2(6.4,9.),.16,vec2(3.2,2.3),vec3(.10,.085,.07),0.);sheet(A,p,vec2(19.,15.),.6,vec2(3.4,4.6),vec3(.42,.012,.018),0.);
    float d=length((p-vec2(3.,14.))/vec2(1.25,1.));gl_FragColor=vec4(dsk*A*(exp(-d*d/210.)*1.35+.05),1.);}`), S); K_.rotation.x = -Math.PI / 2; K_.position.set(0, -15.5, 24);
  const B_ = flat(5.4, 1.5, paint(U, 'uniform vec3 dsk;void main(){vec2 q=(v-.5)*2.;gl_FragColor=vec4(dsk*(3.2*smoothstep(1.,.75,length(q))),1.);}'), S); B_.position.set(17, -5.6, 21);
  const pm = new T.PMREMGenerator(R), at = v3(...AT); let key = '', rt = null;
  // the lights of this instant → the room
  const sync = () => { const k = [L.kP, L.kC, L.rD, L.rC, L.sD, L.sC, L.pC].map(u => u.value.toArray().map(x => x.toFixed(3)).join()).join('|'); if (k === key) return; key = k;
    const put = (o, d, r) => { o.position.copy(d).normalize().multiplyScalar(r); o.lookAt(0, 0, 0); };
    put(W_, L.kP.value, 55); U.wp.value.copy(W_.position); U.win.value.copy(L.kC.value).multiplyScalar(14); put(N_, L.rD.value, 50); U.dp.value.copy(N_.position); U.neo.value.copy(L.rC.value).multiplyScalar(4.5); put(D_, L.sD.value, 46); U.dor.value.copy(L.sC.value).multiplyScalar(11); U.dsk.value.copy(L.pC.value).multiplyScalar(8);
    const old = rt; rt = pm.fromScene(S, 0, .5, 400, {size: 256, position: at}); L.rT.value = rt.texture; if (old) old.dispose(); };
  ROOM.sync = sync; return {S, U, sync, get tex() { return rt; }};
}
