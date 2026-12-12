// A fixed emissive RGB matrix. Coordinates on the panel are measured in
// logical pixels. The only animation in the macro shot is the lens pullback.
const vec3 core=vec3(1.,.64,.227)*3.16;
const float PX=.25, PY=.818;
const vec2 cells=vec2(10.,64.);
const vec3 centre=vec3(1./6.,.5,5./6.);

vec3 bloom(vec2 q,float h,float dist){
 float k=min(.065,h)+.004;
 vec3 light=vec3(1.,.73,.31)*(.42*exp(-max(dist,0.)*1.32/k)+.12*exp(-length(q)*.24/k));
 return light+amber*.18*exp(-abs(q.y)*9./k-abs(q.x)*.38/k);
}

// Gaussian integral, for the true footprint of each luminous aperture.
// At long range the three contributions add at a photosite, including at
// both edges of the column. No replacement gold rectangle is rendered.
vec3 cdf3(vec3 v){
 return .5+.5*tanh(.79788456*v*(1.+.044715*v*v));
}
float cdf(float v){
 return .5+.5*tanh(.79788456*v*(1.+.044715*v*v));
}
vec3 irradiance(vec2 xy,vec2 sigma){
 vec2 rad=sigma*4.1;
 ivec2 lo=ivec2(clamp(floor(xy-rad),vec2(0.),cells));
 ivec2 hi=ivec2(clamp(ceil(xy+rad),vec2(0.),cells));
 if(any(lessThanEqual(hi,lo)))return vec3(0.);
 vec3 xs=vec3(0.);
 float ys=0.;
 for(int k=lo.x;k<hi.x;k++){
   vec3 r=xy.x-float(k)-centre;
   xs+=cdf3((r+.5*PX)/sigma.x)-cdf3((r-.5*PX)/sigma.x);
 }
 for(int k=lo.y;k<hi.y;k++){
   float r=xy.y-float(k)-.5;
   ys+=cdf((r+.5*PY)/sigma.y)-cdf((r-.5*PY)/sigma.y);
 }
 return xs*ys;
}
vec3 panel(vec2 p){
 float pitch=cursor.z/32.;
 float magnification=pitch*804.;
 float macro=S(24.,115.,magnification);
 float tilt=1.-on(.20,4.96);
 vec2 v=p-cursor.xy;
 vec2 q=rot(-.079*tilt)*v;
 // A single plane, receding along the camera axis. All centres remain fixed.
 q.x/=cos(.32*tilt)-.117*q.x*tilt;
 q.y*=1.+.117*q.x*tilt;
 vec2 xy=q/pitch+.5*cells+vec2(.166667,.5)*(1.-on(4.2,6.16));
 vec2 channel=vec2(fract(xy.x*3.)-.5,fract(xy.y)-.5);
 vec2 sub=vec2(channel.x/3.,channel.y);
 vec2 sigma=vec2(.004+.009*tilt*abs(p.x))+(.00111+.00167*gate(1.03,3.01,5.53,7.41))/pitch;
 sigma+=abs(xy-.5*cells)*.0225*gate(.3,2.45,4.9,6.5);
 vec3 flux=irradiance(xy,sigma);
 vec3 c=vec3(0.);
 float glass=0.;
 if(magnification>15.){
   float detail=S(15.,85.,magnification);
   float edge=box(sub,vec2(.5*PX,.5*PY)-.049)-.049;
   float bezel=exp(-abs(edge+.012)*82.);
   float contact=exp(-sq((abs(sub.y)-.368)/.013)-sq(sub.x/.062));
   float bus=.76+.24*sq(cos(38.*sub.x));
   float phosphor=.875+.125*cos(219.*sub.y);
   float face=.73+.43*exp(-sq(sub.x/.078));
   float trace=.55*exp(-sq((sub.x+.078)/.006))+.41*exp(-sq((sub.x-.078)/.006));
   float mask=1.-S(-.022,.017,edge);
   flux*=mix(1.,(.66+.34*mask)*face*(bus*phosphor+.23*trace+.19*contact),detail);
   glass=detail*(.25*bezel+.08*trace+.34*contact+.032);
   // Small diffuse reflections also reveal unlit rows and columns on the glass.
   c+=glass*vec3(.077,.087,.110)*(.5+.5*macro+.19*sin(2.4*q.x+.16));
 }
 // Aperture compensation operates on the whole field, without changing
 // the channel ratios over time. Resolved red and green dominate blue.
 float exposure=.093+.328*(1.-S(8.,62.,magnification))+.579*(1.-S(2.,17.4,magnification));
 c+=core*flux*(exposure/(PX*PY));
 c+=vec3(1.,.76,.47)*dot(flux,vec3(.049,.026,.006))*S(3.,9.,magnification);
 if(magnification>4.5){
    vec3 halo=irradiance(xy,max(vec2(.10),sigma*1.7));
    c+=halo*core*(.07*S(4.5,18.,magnification)+.052*glass);
 }
 // Light scatters around the already resolved character at viewing distance.
 float d=box(v,vec2(cursor.z*.15625,cursor.z));
 c+=bloom(v,cursor.z,d)*(1.-S(2.70,8.90,magnification));
 return c*cursor.w;
}
