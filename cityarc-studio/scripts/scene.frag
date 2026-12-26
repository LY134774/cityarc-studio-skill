#version 330
uniform sampler2D pic,letters;
uniform float p,t,zoom,top,left;
uniform int id;
uniform bool dark;
in vec2 uv;
out vec4 result;
float bell(float x){return exp(-x*x);}
float hash(vec2 a){vec3 v=fract(a.xyx*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
float noise(vec2 a){vec2 i=floor(a),f=fract(a);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
float mist(vec2 a){return .6*noise(a)+.26*noise(a*2.3)+.14*noise(a*5.);}
void main(){
vec2 u=uv;float x=u.x,y=u.y,X=x*2.-1.,h=.444+.222*X*X+.019*X*X*X*X,d=y-h;
float m=smoothstep(.0,.06,d),phase=t*3.;
float wave=sin(y*160.+phase*2.+6.*sin(14.*x+phase))*.38+.62*sin(y*75.+phase+4.*sin(19.*x-phase));
float water=0.;
if(id==1)water=1.-smoothstep(-.13,-.024,d);
if(id==4||id==15)water=smoothstep(.8,.91,y);
if(id>=16)water=smoothstep(.875,.94,y);
if(id==7)water=smoothstep(.35,.7,y);
u+=water*vec2(.004*wave,.0028*sin(phase*1.4+48.*y+19.*x))*smoothstep(0.,.09,min(y,1.-y));
if(id==17)u.x+=.069*(p-.5)*smoothstep(.58,.72,y)*(1.-smoothstep(.897,.99,y))*smoothstep(.0,.12,min(x,1.-x));
if(id==2)u.x-=.039*smoothstep(.44,.56,x)*smoothstep(.3,.95,p)*smoothstep(.76,.88,y);
if(id==3)u.y+=.016*sin(p*10.)*exp(-4.*p)*bell((y-.72)*7.);
if(id==8)u.y+=.004*m*sin(28.*x+18.*y-8.*p)*exp(-p);
if(id==12)u.y+=m*.011*sin(x*8.-p*3.+y*4.);
if(id==13)u.y+=.012*sin(p*3.14)*smoothstep(.3,.6,y);
if(id==11)u.x+=.009*sin(y*17.+p*9.)*bell((x-.8)*9.)*smoothstep(.54,.69,y);
if(id==14){vec2 a=vec2(1.,.5625),v=(u-vec2(.5,1.28))*a;float r=(p-.5)*.053;u=vec2(.5,1.28)+mat2(cos(r),-sin(r),sin(r),cos(r))*v/a;}
if(id!=1&&id<16&&id!=14)u=vec2(.5,.444)+(u-vec2(.5,.444))*(1.-(id==2||id==3?.008:.023)*p);
vec2 q=(u-vec2(left,top))/zoom;
q.y=abs(q.y);
vec3 c=texture(pic,clamp(q,.0005,.9995)).rgb;
if(water>0.)c+=water*(.025*wave+.23*smoothstep(.71,.89,noise(vec2(x*68.,y*235.+phase)+wave*1.6)));
if(id==9||id==11){
float a=mist(vec2(x*10.+1.4*sin(9.*y+t*6.),y*5.+p*2.4));
float k=smoothstep(.38,.83,a)*bell((x-(id==11?.74:.55))*4.)*bell((y-.47)*3.7);
c=mix(c,id==11?vec3(1.,.41,.035):vec3(1.,.955,.87),k*(id==11?.39:.24));}
if(id==10)c+=vec3(.17,.09,.01)*bell((x-.938)*43.)*bell((y-.23-.57*p)*14.);
if(id==15)c+=vec3(.2,.12,.04)*smoothstep(.25,.83,c.r)*p;
if(id==5||id==4)c*=.92+.15*mist(vec2(x*4.+p*.6,y*6.));
if(id==2||id==6||id==12||id==14||id==8){
float s=bell((x+.19*y-1.45*p+.19)*5.);
c+=s*vec3(.145,.125,.08)*smoothstep(.12,.68,c.r)*smoothstep(.33,.49,y);}
if(id==1)c+=.075*bell(6.*(x-.45-.48*sin(t*1.5)))*m*c;
if(id==3){for(int k=0;k<48;k++){float seed=float(k);float a=hash(vec2(seed,2.));float b=hash(vec2(seed,7.));float age=p*1.65;vec2 at=vec2(.546+(a-.5)*age*.92,.91-(.41+b*.95)*age+1.24*age*age);vec2 dr=(uv-at)*vec2(1.78,1.);c+=vec3(.75,.82,.88)*bell(length(dr)*350.)*(1.-smoothstep(.35,.84,age));}}
if(id>=16)c+=vec3(.034,.014,.0)*sin(3.*t)*smoothstep(.41,.75,y);
float lt=bell((x-.5)*4.)*bell((y-.254)*6.7);
c=mix(c,vec3(dark?1.:0.),lt*(dark?.19:.32));
vec2 lab=vec2((x-.5)*1920./840.+.5,(y-.265)*1080./288.+.5);
if(min(lab.x,lab.y)>0.&&max(lab.x,lab.y)<1.){
vec2 l=texture(letters,lab).rg;
c=mix(c,vec3(dark?1.:0.),l.g*.8);
c=mix(c,dark?vec3(.033,.092,.097):vec3(1.,.988,.941),l.r);}
result=vec4(c,1.);
}