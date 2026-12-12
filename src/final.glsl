in vec2 uv;
out vec4 color;
uniform sampler2D label;
uniform vec4 bounds;
uniform float opacity, secondLine;
uniform vec3 colText;
uniform float textShade;
float gull(vec2 p,float t1){
 float z=sin(t1);
 vec2 joint=vec2(.47,.31*z+.07);
 vec2 tip=vec2(1.,.75*z-.2);
 p.x=abs(p.x);
 float d=min(line(p,vec2(0),joint),line(p,joint,tip));
 return 1.-S(.015,.085+.049*(1.-sat(p.x)),d);
}
vec3 halo(vec2 p){
 vec2 q=p-cursor.xy;
 float h=cursor.z;
 float a=abs(cursor.w);
 // Water bead, star and cursor are the same geometry at changing scales.
 float bead=gate(23.9,25.62,36.0,39.4)+gate(114.,118.,164.,166.7)
           +gate(182.,187.,194.,197.)+gate(257.22,258.55,269.74,270.);
 float r=h*mix(.156,.63,bead);
 float rounding=.94*r*bead;
 float dd=box(q,vec2(r,h)-rounding)-rounding;
 vec3 c=bloom(q,h,dd);
 float typed=on(235.25,237.6)*(1.-on(257.1,258.1));
 c*=1.-.78*typed;
 vec3 material=mix(core,vec3(2.4,1.91,1.18),typed);
 c+=material*(1.-S(-.0005,.00078,dd));
 float spec=gate(134.,138.9,164.,165.85);
 c+=amber*spec*.38*(exp(-abs(q.x)*680.-abs(q.y)*34.)+exp(-abs(q.y)*690.-abs(q.x)*29.));
 return c*a;
}
vec3 glow(vec2 st,float l){
 // Use the same angular radius at both output sizes.
 l+=log2(max(1.,res.y/(1608.*viewSpan.y)));
 vec2 v=exp2(l)*.42/res;
 return .25*(textureLod(buf,st+vec2(-v.x,v.y),l).rgb+textureLod(buf,st+vec2(v.x,v.y),l).rgb+textureLod(buf,st-v,l).rgb+textureLod(buf,st+v,l).rgb);
}
void main(){
 vec2 st=vec2(uv.x,1.-uv.y);
 vec2 p=(st-.5)*viewSpan;
 vec3 c=textureLod(buf,st,0.).rgb;
 c+=.123*glow(st,3.25)+.123*glow(st,5.45)+.183*glow(st,6.9);

 if(t>214. && t<234.){
   vec2 q=p-sunP;
   vec2 cc=vec2(q.x,-q.y)/vec2(.482,.435)+vec2(.5,.47);
   float a=texture(titleTex,cc).r*(1.-S(.171,.202,length(q)))*on(214.,222.);
   c*=1.-a*.44;
 }
 if(t>=202. && t<230.){
  for(int i=0;i<7;i++){
   float f=float(i);
   vec2 origin=vec2(-1.45+.112*(t-202.)-.06*f,.25-.033*f+.055*sin(.53*t+f*.43));
   vec2 q=rot(.114*sin(.69*t+f))*((p-origin)/(.007+.0065*H(f+8.)));
   if(abs(q.x)<1.1&&abs(q.y)<1.)c*=1.-.94*gull(q,6.4*t+3.5*f);
  }
 }
 if(cursor.w!=0. && t>212. && t<234.){
  vec2 d=p-cursor.xy;
  float len=on(215.4,223.4)*(.49+.48*(viewSpan.y-1.));
  float fade=on(213.,220.);
  float dis=-d.y-cursor.z;
  float th=.003*sat(dis*9.)*sin(323.*p.y+4.*fb(p*32.)+1.75*t);
  float x=d.x+th+.042*sin((t-214.)*.246)*dis;
  c*=1.-.89*fade*S(-.002,.004,dis)*(1.-S(.5*len+.005,len+.01,dis))*(1.-S(.002+.013*dis,.005+.023*dis,abs(x)));
 }
 // The advancing sea light turns into a silhouette from its upper
 // edge down. The base stays anchored to the reflection throughout.
 float eclipse=(cursor.w>0. && t<234.)?on(211.50,214.15):0.;
 float backlight=(cursor.w<0.)?1.:eclipse;
 if(t<18. && cursor.w>0.)c+=panel(p)*on(.19,1.56);
 else if(cursor.w>0.){
  if(t>87. && t<101.75)c*=1.-.70*exp(-length(p-cursor.xy)*34.)*gate(87.,89.,99.,101.);
  c+=halo(p)*(1.-backlight*backlight);
 }
 if(backlight>0.){
  vec2 q=p-cursor.xy;
  float front=mix(1.25,-1.25,backlight);
  float ink=S(front-.23,front+.23,q.y/max(cursor.z,.0001));
  float d=box(q,vec2(cursor.z*.156,cursor.z));
  c=mix(c,vec3(.016,.005,.003),ink*(1.-S(-.0005,.0007,d)));
 }
 if(cursor.w>0. && ((t>36.&&t<89.)||(t>192.&&t<226.))){
  float v=live*sat(cursor.w)*(1.-backlight);
  vec2 d=p-cursor.xy;
  float refl=exp(-abs(d.x+.003*sin(227.*p.y+4.*t))/.018)*exp(-abs(d.y)*10.)*S(.0,.036,-d.y);
  c+=amber*v*refl*(.54+.54*sin(574.*p.y+2.*t+7.*n(p*56.)));
 }
 float flare=gate(191.98,192.34,192.42,195.3);
 c+=pearl*flare*exp(-abs(p.x-sunP.x)*3.1-abs(p.y-sunP.y)*6.5)*2.45;
 c*=1.-.44*pow(sat(length(p*vec2(.66,1.42)/mix(vec2(1.),viewSpan/vec2(asp,1.),.65))),2.45);
 c=pow(1.-exp(-max(c,vec3(0.))*1.12),vec3(.79));
 if(opacity>.001){
   vec2 q=(vec2(p.x,-p.y)-bounds.xy)/bounds.zw;
   vec2 v=(q-.5)*bounds.zw;
   if(textShade>0.)c*=1.-textShade*exp(-2.24*sq(v.x/(bounds.z*.76))-1.8*sq(v.y/(bounds.w*.99)));
   if(min(q.x,q.y)>0.&&max(q.x,q.y)<1.){
     float a=texture(label,q).r*(q.y>.465?secondLine:1.);
     c=mix(c,colText,a*opacity);
   }
 }
 float noise=hash(gl_FragCoord.xy+mod(floor(t*24.),99.)*vec2(53.,167.))-.5;
 c+=noise*min(.015,.001+.10*length(c));
 color=vec4(c,1.);
}
