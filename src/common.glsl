#version 430
uniform float t;
uniform vec2 res;
// Scene units visible across the gate, shared by all three render passes.
uniform vec2 viewSpan;
uniform sampler2D atlas, art, buf, titleTex;
uniform vec4 cursor;
uniform float seaH, sunY, hot, dusk, day, live, fore, nearWord, fall, rain;
uniform vec2 sunP;
const float PI=3.14159265359,TAU=6.28318530718,asp=1920./804.;
#define sat(x) clamp(x,0.,1.)
float S(float a,float b,float x){return smoothstep(a,b,x);}
float on(float a,float b){return S(a,b,t);}
float gate(float a,float b,float c,float d){return on(a,b)*(1.-on(c,d));}
float sq(float x){return x*x;}
float len2(vec2 x){return dot(x,x);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float H(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float hash(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 h3(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.xxy+q.yzz)*q.zyx);}
float n(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}
float fb(vec2 p){
 float r=0.,w=.5; for(int i=0;i<6;i++){r+=w*n(p);p=mat2(1.65,-1.21,1.21,1.65)*p+3.47;w*=.5;}return r;
}
float box(vec2 p,vec2 b){vec2 d=abs(p)-b;return length(max(d,vec2(0)))+min(max(d.x,d.y),0.);}
float line(vec2 p,vec2 a,vec2 b){
 vec2 x=p-a,d=b-a;return length(x-d*sat(dot(x,d)/dot(d,d)));
}
float ring(vec2 p,float r,float w){return 1.-S(w*.3,w,abs(length(p)-r));}
float fh(float v){return (1.-S(.35,1.,abs(v)));}
const vec3 ice=vec3(.40,.737,1.), pearl=vec3(.95,1.,1.), amber=vec3(1.,.56,.203),sunny=vec3(1.,.79,.4);
float swell(vec2 q){
 return (.086*sin(1.23*q.y+.7*sin(q.x*.84+t*.38)+t*1.31)
 +.037*sin(2.29*q.y+.72*q.x+t*1.58)
 +.023*sin(-1.3*q.x+4.6*q.y+t*2.33)
 +.076*sin(.41*q.x-.67*q.y-t*.93));
}
float level(vec2 q){return swell(q)+.014*sin(10.*q.y+3.*q.x+t*2.4);}
float waterZ(){return t*.32+3.*on(36.,57.)+3.6*on(192.,215.);}
float eye(){return 1.14+.25*sin(t*.29)+.7*on(38.,49.)-.62*on(49.,58.)+1.3*gate(192.,202.,203.,219.);}
float drift(){return .5*sin(t*.21)+.7*on(199.,211.);}
vec2 seaProj(vec3 q){return vec2(q.x,q.y-eye())*1.28/q.z+vec2(0,seaH);}
float arand(float a,float b){return hash(vec2(a,b));}
float sunR(){return .063+.139*on(201.,224.);}
float phase(float a){return (1.-cos(PI*sat(a)))*.5;}
