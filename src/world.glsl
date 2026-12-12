in vec2 uv;
out vec4 color;
float stars(vec2 p, float scale,float seed){
 p=p*scale+vec2(seed+t*.012,seed);
 vec3 h=h3(floor(p));
 float r=length(fract(p)-.14-.72*h.xy);
 return (1.-S(.004,.036+.06*h.x,r))*pow(h.z,10.)*(.6+.4*sin(t*(.5+2.*h.x)+90.*h.y));
}
vec3 space(vec2 p){
 float cloud=fb(rot(.33)*p*vec2(1.7,6.1)-vec2(.024*t,2.4));
 return (.014*pow(cloud*1.73,5.)+.003)*vec3(.28,.58,.91)
 +(.52*stars(p,37.,22.)+.14*stars(p,86.,64.))*mix(ice,pearl,cloud);
}
vec3 dawn(vec2 p){
 vec2 d=p-sunP;
 float R=sunR(), dist=length(d);
 float cy=p.y-seaH;
 float fog=exp(-abs(cy)*5.);
 vec2 z=vec2(p.x*.98,cy*3.);
 float vapour=fb(z*2.+vec2(.017*t,53.));
 float vapor2=fb(z*vec2(1.3,8.)-vec2(.012*t,37.));
 vec3 sky=space(p)*(1.-day)+ice*(.16*fog+.016)*(.35+vapour);
 float beams=fb(vec2(atan(d.y,d.x)*19.+1.2*sin(t*.11),.38*t));
 sky+=ice*(.28+sq(beams)*1.6)*exp(-dist*6.);
 if(t<100.){
  float hills=.095*pow(fb(vec2(p.x*3.+.021*t,4.)),1.38)+.016;
  hills+=.063*pow(fb(vec2(p.x*10.-.01*t,11.)),2.);
  hills*=S(.1,.87,abs(p.x-.13));
  sky*=.25+.75*S(hills-.002,hills+.003,cy);
  sky+=ice*.14*exp(-abs(hills-cy)*50.);
 }else{
  vec3 air=mix(vec3(.115,.113,.249),vec3(.745,.192,.095),pow(fog,.7));
  air=mix(air,vec3(.64,.236,.148),exp(-length(d)*1.67));
  float haze=pow(vapour,2.)*.6+S(.4,.81,vapor2)*.46;
  air*=.48+.45*vapour+.14*beams;
  air+=vec3(1.,.45,.21)*haze*(.074+.62*fog);
  float vr=length(d*vec2(1.,.83));
  air+=vec3(.94,.402,.15)*exp(-vr*3.9)*(.65+.8*beams);
  sky=mix(sky,air,dusk);
  float flash=on(192.,192.25)*exp(-abs(t-192.)*.6);
  sky+=mix(ice,amber,dusk)*(.35+flash*1.3)*exp(-abs(d.x)*3.5-abs(cy)*39.)*hot;
  float wet=(.004+.021*sq(vapor2))*exp(-abs(cy)*9.);
  float disk=1.-S(R-.001,R+.0015,dist+.004*wet);
  float v=(.8+.16*sin(500.*p.y+fb(p*10.)*15.))*wet;
  vec3 solar=mix(vec3(1.,.48,.13),vec3(1.,.87,.47),sat((d.y/R+1.)*.48));
  sky+=solar*hot*disk*(3.2-.76*day)*(1.-3.*wet-3.*v);
  sky+=mix(pearl,vec3(1.,.614,.25),dusk)*hot*(.82+flash*3.)*exp(-max(0.,dist-R)*10.);
  sky+=amber*hot*(.26+.84*day)*pow(1.-S(.001,.35,vr),2.);
  sky*=1.-day*.42*S(.49,.64,vapor2)*S(-.12,.05,cy)*(1.-S(.03,.41,cy))*(1.-disk*.84);
 }
 return sky;
}
vec3 ocean(vec2 p){
 float dy=max(.00002,seaH-p.y);
 float z=eye()*1.28/(dy+.004);
 vec2 q=vec2(z*p.x/1.28+drift(),z+waterZ());
 float sw=swell(q);
 vec2 a=q*vec2(1.14,6.8);
 float aa=dy*dy*230./eye();
 // filtered, horizontally stretched wavelets
 float m=n(a+vec2(-.67*t,t*1.4))-.5;
 float b=n(a*vec2(3.,3.46)+vec2(1.2*t,t*2.1))-.5;
 float c=n(a*vec2(9.,7.6)+vec2(-t,2.82*t))-.5;
 float rip=(m*S(.10,.93,aa)+b*.72*S(.27,2.2,aa)+c*.54*S(.78,6.,aa))+sw;
 float farp=1.-S(.001,.10,dy);
 vec2 fine=p*vec2(195.,380.)+vec2(sin(t*.4),6.*t);
 rip+=.34*(n(fine)-.5)*(.15+.85*farp);
 float crest=sat(.35+rip*1.06+sw);
 float sx=p.x-sunP.x;
 float w=.014+.052*dy+day*sunR()*.64+.046*hot;
 float lane=exp(-abs(sx+.098*rip)/(.15+w));
 float spark=sat(.38+rip*(1.1+.6*day)+.48*b*S(.15,1.,aa)+farp*.14);
 float glitter=pow(spark,6.)*exp(-sq((sx+rip*.265)/(.065+w+.18*dy)));
 float hair=pow(sat(.44+.55*sw+.46*m+.36*b+.5*c),9.)*S(.12,1.,aa);
 vec3 cold=vec3(.006,.016,.034);
 vec3 warm=vec3(.046,.014,.028);
 vec3 sea=mix(cold,warm,dusk)*(.34+.93*crest);
 vec3 light=mix(vec3(.38,.7,1.),vec3(1.,.355,.12),dusk);
 float amt=.25+hot*1.16;
 sea+=light*((.17*farp+.047+sq(crest)*.23)*(.095+lane*amt)+hair*.38);
 sea+=mix(ice,sunny,dusk)*((.41+hot*3.7)*glitter+.24*hair+.25*lane*pow(farp,2.));
 sea+=light*(.032+.22*farp)*(.58+n(vec2(27.*p.x,dy*838.-t))*.42)*exp(-dy*18.);
 sea+=mix(ice,amber,dusk)*(.08+.73*hot)*exp(-abs(sx)*12.-dy*30.);
 if(t>190.) {
  float xx=sx+(.23*rip+.22*b)*dy;
  float path=exp(-sq(xx/(w+.15*dy)));
  sea+=hot*vec3(1.,.49,.12)*(.27*path*sq(crest)+.37*pow(path,2.)*exp(-dy*4.)+.06*lane);
 }
 return sea;
}
vec3 tides(vec2 p){
 vec3 c=p.y>=seaH?dawn(p):ocean(p);
 c+=mix(ice,amber,dusk)*(.015+hot*.14)*exp(-abs(seaH-p.y)*207.);
 return c;
}
vec3 ripple(vec2 p){
 float f=t-25.6;
 vec2 x=p;
 x.y+=.117;
 x*=1.-.48*on(27.,39.);
 x.y*=1.+.75*on(30.,40.);
 float a=atan(x.y,x.x);
 float r=length(x)+.0016*sin(a*9.+t)+.002*fb(p*20.);
 float b=r-.125*f;
 float z=sq(.5+.5*cos(b*84.));
 float w=exp(-abs(b)*7.)*z*z+.26*exp(-abs(b+.12)*3.5)*z;
 vec3 c=space(p)*.33+ice*exp(-3.*r)*.029;
 c+=ice*on(25.55,25.8)*(.26*w+.14*exp(-abs(b)*32.))*(.5+.9*fb(p*8.));
 return c;
}
vec3 forest(vec2 p){
 float dd=fb(p*vec2(2.,4.)+vec2(.048*t,.14));
 float shafts=pow(n(vec2(p.x*10.-p.y*4.5+.21*t,3.)),2.)*.7+.3*fb(vec2(p.x*25.-p.y*11.+.28*t,1.));
 float r=length((p-vec2(.36,.19))*vec2(.74,1.));
 vec3 c=ice*(.007+.39*exp(-r*2.65)*(.3+.55*shafts+.62*dd));
 c*=.32+.88*S(-.3,.02,p.y);
 c+=ice*.095*exp(-abs(p.y+.19)*7.)*dd;
 c+=amber*pow(1.-S(.0,.65,r),4.)*.18;
 return c;
}
vec3 tunnel(vec2 p){
 float a=sin(t*.64)*.42;
 vec2 v=rot(a)*(p-cursor.xy);
 float r=length(v);
 float ang=atan(v.y,v.x);
 vec2 x=rot(.64*t+log(.01+r)*2.3)*v/(r+.003);
 float k=fb(x*2.+vec2(.6*t,0.)-r*6.);
 vec3 c=mix(ice,vec3(1.,.76,.59),sq(k))*(.024+.51*pow(k,3.))*exp(-1.5*r)*S(.008,.16,r);
 c+=amber*.084*exp(-r*10.)*on(97.,101.);
 return c;
}
vec3 library(vec2 p){
 float a=on(109.,120.);
 vec2 x=rot(.12*sin(.42*t)*gate(106.,111.,116.,121.))*p;
 vec2 q=x-vec2(.08*sin(.36*t),.13*a);
 float k=fb(x*vec2(1.6,3.)+t*.019);
 float r=length(q*vec2(1.,.68));
 return vec3(.41,.56,.8)*(.011+.20*exp(-r*3.)*(.67+k)+.062*exp(-abs(q.x)*14.));
}
vec3 orrery(vec2 p){
 vec2 d=p-vec2(0,.057);
 float r=length(d);
 float k=fb(p*3.+vec2(.03*t,0.));
 vec3 c=space(p)*.35+vec3(.16,.34,.52)*(.012+.14*exp(-r*4.))*(.54+k);
 float R=.252*(.28+.72*on(120.,124.))*(1.-.97*on(132.5,137.));
 float sd=abs(r-R);
 if(r<R)c*=.4;
 c+=vec3(.52,.83,1.)*(.11*exp(-sd*38.)+.27*exp(-sd*470.));
 float bands=0.;
 for(int i=1;i<4;i++){
  float a=float(i);
  vec2 g=rot(a*1.76+t*.048)*d;
  g.y*=2.8+.78*sin(t*.54+a);
  float rr=R*(1.42+.17*a);
  float arc=abs(length(g)-rr);
  bands+=.15*(1.-S(.0001,.0024,arc));
  vec2 pos=rr*vec2(cos(.51*t+a*4.),sin(.51*t+a*4.));
  bands+=3.*exp(-length(g-pos)*222.);
 }
 c+=mix(ice,amber,.28)*bands*gate(121.,124.,133.,136.);
 // One amber orbital path shares the exact projection of the cursor.
 vec2 equator=vec2(d.x/1.31,(d.y-.18*d.x)/.72);
 c+=amber*.226*(1.-S(.00012,.00155,abs(length(equator)-R)))*gate(120.,122.,132.4,134.6);
 c+=amber*exp(-r*20.)*(.08+on(128.,136.));
 return c;
}


// A window, from three points in a life.
float pane(vec2 p,float blur){
 float a=1.-S(-blur,blur,box(p,vec2(.412,.593+.48*(viewSpan.y-1.))));
 a*=S(.013-blur,.013+blur,abs(p.x));
 a*=S(.014-blur,.014+blur,abs(p.y-.198));
 return a;
}
float leaf(vec2 q){
 q+=.011*vec2(sin(5.*q.y+.87*t)+.45*cos(q.x*11.+1.3*t),.31*sin(12.*q.x+t*1.2));
 return textureLod(art,clamp(q,.001,.999),2.25+.52*sin(t)).r;
}
float starshape(vec2 p,float r){
 float a=atan(p.x,p.y);float k=abs(mod(a+PI*.2,TAU*.2)-PI*.2);
 return length(p)*cos(k-1.108)-r*.446;
}
float mobile(vec2 p){
 float v=1.;
 vec2 a=vec2(.47,.55),b=vec2(.477+.043*sin(.74*t),.308);
 a+=(a-b)*max(0.,viewSpan.y-1.)*.85/.242;
 v=min(v,line(p,a,b)-.0016);
 float sl=.055*sin(.8*t);
 for(int j=0;j<2;j++){
  float k=float(j);
  vec2 base=b+vec2(0.,-.103*k);
  v=min(v,line(p,b,base)-.001);
  float l=.31*(j==0?cos(.226*(t-159.)):sin(.226*(t-159.)));
  vec2 d=vec2(l,sl*l);
  v=min(v,line(p,base+d,base-d)-.0034);
  for(int i=-1;i<=1;i+=2){
   float f=float(i);
   vec2 q=base+f*d;
   vec2 pos=q+vec2(.019*sin(1.6*t+f+k),-.235+.086*f+.06*k);
   v=min(v,line(p,q,pos-vec2(0.,(j==0&&i<0)?.052:0.))-.00135);
   vec2 w=rot(.17*sin(.91*t+f)+f*.28)*(p-pos);
   if(j==0&&i<0) v=min(v,max(length(w)-.081,.076-length(w-vec2(.037,.018))));
   else v=min(v,starshape(w*vec2(1.+.65*sq(sin(.75*t+k+f)),1),.062-.016*f));
   v=min(v,length((p-q)*vec2(1.,.64))-.006);
  }
 }
 return 1.-S(-.001,.0012,v);
}
vec3 windowLight(vec2 p){
 vec2 x=p;
 float moving=on(145.,155.);
 float final=on(155.,162.);
 vec2 s=vec2(.44,.075);
 float lighting=.95-.22*moving+.12*final;
 float haze=fb(p*2.+vec2(.016*t,11.));
 vec3 c=vec3(.01,.009,.02)+vec3(.112,.051,.025)*(.48+haze)*exp(-length(p-s)*1.72);
 vec3 baseWall=c;
 vec3 oldPane=c;
 if(t<146.9){
  vec2 q=(p-s)*.99;
  q.x+=q.y*.46-.028*(t-141.);
  q.y+=.12*q.x;
  float b=.008+.011*sat(-q.x+.44);
  float a=pane(q,b);
  float f=leaf(vec2(.48,.5)+q*vec2(.92,.77)+.05);
  float h=1.-.81*f;
  float dust=.96+.3*(fb(p*vec2(177.,107.))-.5);
  c+=vec3(1.3,.59,.2)*a*h*(.7+.4*fb(p*vec2(3,11)))*dust;
  c+=vec3(.21,.085,.022)*pane(q,.16)*h;
  c*=.72+.28*sat(.51+q.y);
  oldPane=c;
 }
 if(t>=145.2){
  c=baseWall;
  vec2 q=(p-vec2(.48,.07))*mix(1.,.879,final);
  q.x-=.04*sin(t*.35);
  float k=on(147.55,153.55);
  float sun=exp(-length(q-vec2(.18,.08))*5.);
  float a=pane(q,.002);
  vec3 view=mix(vec3(.248,.359,.549),vec3(2.4,1.35,.46),.12+.56*S(-.25,.64,.32-q.y)+sun*.55);
  for(int j=0;j<3;j++){
   float fj=float(j);
   float ridge=-.25-fj*.118+.204*(fb(vec2(q.x*3.4+fj,27.+4.*fj))-.51)+.033*n(vec2(46.*q.x,fj));
   view=mix(view,mix(vec3(.58,.31,.24),vec3(.078,.041,.071),fj*.43),1.-S(ridge-.004,ridge+.004,q.y));
  }
  view+=sun*sun*vec3(1.24,.59,.17);
  c+=a*view+vec3(.103,.04,.014)*pane(q,.148);
  float wx=abs(q.x-.004)+.017*sin(5.*q.y+.77*t)+.018*sin(8.*q.y-.93*t);
  float curtain=wx-(.003+.379*k-.048*sin(3.4*q.y+.31*t));
  float folds=.5+.5*sin(65.*curtain+.7*sin(24.*curtain+.62*t)+.51*q.y+1.2);
  float drape=S(-.003,.003,curtain)*(1.-S(.49,.52,wx));
  float g=(.12+.14*folds+.08*pow(folds,3.)+.046*sin(141.*curtain))*(.48+.52*k);
  c=mix(c,c*g+vec3(.18,.096,.058)*g,drape);
  c+=vec3(.28,.12,.042)*exp(-length(q)*3.)*k;
  if(t>=156.) {
   float silhouette=mobile(p-vec2(.04,.38)*(1.-on(156.,158.55)))*on(156.,156.83);
   vec3 old=c;
   c=mix(c*vec3(.63,.75,1.1),c*vec3(1.19,1.01,.72),on(161.04,162.99))*(.81+.19*on(161.,163.))+vec3(.012,.007,.003);

   c=mix(old,c,on(156.,157.7));
   c*=1.-.982*silhouette;
  }
 }
 c=mix(oldPane,c,on(145.2,146.9));
 c+=vec3(.082,.032,.012)*pow(n(vec2((p.x-p.y*.53)*7.+.23*t,4.)),2.)*exp(-length(p-s)*2.);
 return c*lighting;
}
vec3 shadeField(vec2 p){
 float u=on(168.,186.);
 float h=mix(.066+.064*sin((t-168.)*.15),seaH,on(187.,188.));
 vec2 light=vec2(.26*cos(.17*(t-168.))*(1.-on(184.,189.8)),h);
 vec2 q=p-light;
 float vv=fb(p*3.+vec2(.033*t,3.));
 vec3 c=ice*(.004+.039*vv+.20*exp(-abs(q.y)*9.-abs(q.x)*1.4));
 c+=space(p)*.5;
 if(q.y<.0){
   float d=.71/(-q.y+.0001);
   vec2 w=vec2(q.x*d,d);
   float tx=fb(w*vec2(2.,8.)*.4);
   c=vec3(.014,.021,.038)*(.48+.75*tx)+ice*(.107+.13*u)*exp(q.y*4.5-abs(q.x)*1.36);
   c+=vec3(.38,.162,.061)*u*exp(q.y*3.4-abs(q.x)*3.);
   float z=0.;
   for(int j=0;j<10;j++){
      float a=float(j);
      float m=1.86+.43*mod(3.*a,10.)+.17*sin(a*7.83);
      float k=(-1.+2.*mod(a,2.))*(.31+.56*mod(a*.77,1.)+1.1*mod(a*.316,1.))+.18*(t-182.)*.17;
      float l=abs(q.x+k*q.y);
      float post=.025+.012*H(a+25.);

      float shade=(1.-S(post*.84,post+.006,abs(w.x-k*.71)))*S(.0,.035,m-d);
      c*=1.-.90*shade*on(168.+a*.48,170.+a*.48);
      float words=floor((m-d)*6.);
      vec2 at=vec2(fract((m-d)*6.),.5+(w.x-k*.71)/(.042+.012*sat(m-d)));
      float gi=40.+mod(words*7.+a*3.,20.);
      if(at.y>.0 && at.y<1. && shade>.01) {
        float wt=textureLod(atlas,(at+vec2(mod(gi,8.),floor(gi/8.)))/8.,3.4).r;
        c+=wt*mix(ice,amber,u)*(.22+.35*u)*on(169.+a*.48,171.+a*.48);
      }
      float ft=-.71/m;
      float v=S(ft-.006,ft+.005,q.y)*(1.-S(-.01,.0,q.y));
      z+=v*exp(-l*560.)*on(175.+a*.76,177.+a*.76);
   }
   c+=z*amber*(.31+1.6*u);
 }
 for(int j=0;j<10;j++){
    float a=float(j);
    float m=1.86+.43*mod(3.*a,10.)+.17*sin(a*7.83);
    float k=(-1.+2.*mod(a,2.))*(.31+.56*mod(a*.77,1.)+1.1*mod(a*.316,1.))+.18*(t-182.)*.17;
    vec2 base=vec2(k*.71/m,-.71/m);
    float w=.025+.012*H(a+25.);
    float size=(.29+.33*H(a+58.))/m*on(168.+a*.48,170.+a*.48);
    vec2 o=q-base;
    float b=box(o-vec2(0,size*.5),vec2(w/m,size*.5));
    c=mix(c,vec3(.003,.006,.009),1.-S(-.001,.001,b));
    c+=amber*.48*exp(-abs(b)*330.)*sat(.46-.6*sign(base.x)*o.x*m/w)*on(170.,184.)*sat(size*17.);
 }
 c+=amber*(.32+on(184.,188.)*2.)*exp(-length(q)*19.-abs(q.y)*7.);
 c+=sunny*.5*on(179.,189.)*exp(-abs(q.y)*440.-abs(q.x)*6.);
 return c;
}
void main(){
 vec2 p=(uv-.5)*viewSpan;
 vec3 c=vec3(0.);
 if(t<20.){c=vec3(.001,.002,.003)*on(2.,7.);}
 else if(t<40.){c=ripple(p)*on(20.,26.);if(t>=36.)c=mix(c,tides(p),on(36.,40.));}
 else if(t<59.){c=tides(p);if(t>54.)c=mix(c,forest(p),on(54.,59.));}
 else if(t<77.){c=forest(p);if(t>73.)c=mix(c,tides(p),on(73.,77.));}
 else if(t<89.){c=tides(p)*(1.-.84*gate(81.,83.,86.,88.));if(t>87.)c=mix(c,tunnel(p),on(87.,89.));}
 else if(t<101.75)c=tunnel(p);
 else if(t<121.){c=library(p)*on(106.,110.);if(t>=118.)c=mix(c,orrery(p),on(118.,121.));}
 else if(t<137.)c=orrery(p)*(1.-on(134.,137.));
 else if(t<169.){c=windowLight(p)*on(137.,139.2);
    if(t>164.2)c=mix(c,shadeField(p),on(164.2,169.));}
 else if(t<192.){c=shadeField(p);if(t>188.)c=mix(c,tides(p)*(.48+.52*on(191.66,192.)),on(188.,191.5));}
 else if(t<234.)c=tides(p);
 else c=vec3(.0005,.001,.0015)*(1.-on(256.,258.));
 color=vec4(c,1.);
}
