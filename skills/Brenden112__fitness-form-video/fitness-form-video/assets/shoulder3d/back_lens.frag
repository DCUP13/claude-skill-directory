#version 330
in vec3 eye,nn,rest; in float id,factor;
uniform float highlight,trap,glass;
out vec4 result;
float sat(float a){return clamp(a,0.,1.);}
float sq(float x){return x*x;}
float gl(float d,float rad){return exp(-sq(d/rad));}
float ridge(float d,float rad){return gl(d,rad)*.7+gl(d,.39*rad)*.3;}
float hsh(float x){return fract(sin(mod(x,1453.)*11.736)*149.31);}
float noises(float x){float a=floor(x);float f=fract(x);return mix(hsh(a),hsh(a+1.),f*f*(3.-2.*f));}
float fbr(float phi, float along, float w){
 float u=phi*157.*w;
 float line=u+(.088+.08*sin(u*.7))*sin(23.*along+u*.87)+.057*sin(67.*along+u*.5)+.017*sin(117.*along+u*1.5);
 float fade=1.-smoothstep(.39,1.53,fwidth(line));
 float depth=.83*(noises(line*1.01)-.5)+.59*(noises(line*2.22)-.5)+.36*(noises(line*4.8)-.5)+.21*(noises(line*11.2)-.5);
 return fade*(depth+.068*sin(12.5664*line))+.23*(noises(u*.34)-.5);
}
vec3 bump(vec3 p,vec3 n,float h){
 vec3 v1=dFdx(p),v2=dFdy(p),a=cross(v2,n),b=cross(n,v1);
 float det=dot(v1,a);
 vec3 slope=sign(det)*(dFdx(h)*a+dFdy(h)*b);
 return normalize(n*max(1.e-12,abs(det))-slope);
}
void main(){
 vec3 n=normalize(nn); if(n.z<0.)n=-n;
 float x=abs(rest.x),y=rest.y,z=rest.z;
 float back=1.-smoothstep(-.072,-.018,z);
 float hum=smoothstep(.15,.25,x-.48*(y-.4))*smoothstep(.164,.289,x);
 float a=.482*(x-.209)-.876*(y-.519);
 float r=.876*(x-.209)+.482*(y-.519);
 float shell=smoothstep(.05,.144,y)*(1.-smoothstep(.659,.751,y));
 float shoulder=smoothstep(.151,.214,x)*smoothstep(.351,.42,y);
 float clav=gl(y-.618+.268*x,.048);
 // Surface territories follow the A-pose UVs before any arm rotation.
 float Dupper=(y-.577)+.08*(x-.15);
 float inner=.143+.36*(.562-y)+.03*smoothstep(.543,.623,y);
 float distD=max(inner-x, a-.163+.69*abs(r-.056)+2.86*sq(r-.056));
 float cap=(1.-smoothstep(-.008,.007,distD))*smoothstep(.303,.369,y);
 float midHat=smoothstep(-.012,.065,r);
 float tendonD=sat(gl(a-.14,.026)+.38*gl(y-.624,.013));
 float corner=clamp((y-.235)/.32,0.,1.);
 float bound=.004+.159*pow(corner,1.39);
 bound=mix(bound,.188-.137*smoothstep(.567,.714,y),smoothstep(.553,.584,y));
 float Td=max(x-bound,.235-y);
 float Tr=(1.-smoothstep(-.005,.005,Td))*smoothstep(.001,.007,x)*back*(1.-cap)*(1.-smoothstep(.652,.73,y));
 float outer=1.-smoothstep(.612,.66,y);
 float band=gl(y-(.477+.454*x),.009);
 float wall=smoothstep(.15,.218,x+.42*(.425-y))*smoothstep(.197,.249,x);
 float armp=smoothstep(.19,.248,x)*smoothstep(.383,.328,y);
 float sideArm=sat(smoothstep(.17,.233,x)*(1.-smoothstep(.33,.384,y))+smoothstep(.185,.277,x));
 float cuff=smoothstep(.412,.451,y-.21*x)*(1.-smoothstep(.54,.592,y))*back*(1.-sideArm);
 float under=gl(y-.361-.52*x,.033)*back*smoothstep(.062,.14,x)*(1.-sideArm);
 float strip=gl(x,.0085)*back*(1.-smoothstep(.655,.702,y));
 float lats=back*(1.-sideArm)*(1.-Tr)*(1.-cap);
 float trapCord=gl(x,.0105+.009*gl(y-.61,.054))*(1.-smoothstep(.694,.739,y))*back;
 float shoulderEdge=ridge(distD,.006)*smoothstep(.354,.461,y);
 float trapEdge=ridge(Td,.0055)*back*smoothstep(.24,.342,y)*(1.-cap);
 float ridge1=gl(y-.402-.244*x,.006)*smoothstep(.038,.115,x);
 float ridge2=gl(y-.346-.386*x,.007)*smoothstep(.061,.113,x);
 float rearPart=gl(r+.017+.255*(a-.06),.0055);
 float blend=sat(Tr+cap);
 // Each muscle family has its own fiber direction and its own softer insertion.
 float dl=fbr((z+.22*r+.027)+.26*a+.92*sq(a+.028),a,1.36);
 float dp=fbr((r+.035)*(.95+4.1*a)+.39*sq(a+.121),a,1.22);
 float deltoidFib=mix(dp,dl,smoothstep(.024,.083,r));
 float upper=fbr(x+.97*(y-.51)-3.65*sq(y-.622),x-y,1.44);
 float crossFib=fbr((y-.495-.06*x)*(.91+.96*x),x,1.42);
 float low=fbr((x-.121)*(1.19+1.9*(y-.4))-.41*(y-.438),y,1.25);
 float trapFib=mix(mix(low,crossFib,smoothstep(.435,.511,y)),upper,smoothstep(.554,.605,y));
 float latsFib=fbr((x-.13)*(.90+.93*y)-.515*y+.6*sq(y-.27),y,1.12);
 float limbFib=fbr(.869*r+.31*z-1.31*sq(a-.135),a,1.47);
 float rotFib=fbr((y-.46)*(1.+2.*x)-.14*x,x,1.23);
 float fibers=mix(mix(latsFib,rotFib,cuff),limbFib,sideArm);
 fibers=mix(mix(fibers,trapFib,Tr),deltoidFib,cap);
 float litCap=cap*highlight,litT=Tr*trap;
 float lig=sat(trapCord+.41*tendonD*cap+.43*band*Tr+.15*gl(x,.019))*(1.-smoothstep(.65,.719,y));
 float valleys=shoulderEdge*.92+trapEdge*.72+.79*lats*(ridge1+ridge2)+.42*cap*rearPart+.72*strip;
 float form=.0065*gl(Td+.03,.027)*Tr+.004*Tr*gl(x-.042,.024)+.004*cap*gl(r-.014,.023);
 form+=.0073*gl(x-.097-.615*(y-.334),.047)*lats+.006*under+.004*cuff;
 form+=.003*gl(x-.037,.016)*lats+.004*gl(r,.026)*sideArm;
 float grooves=valleys*.0026+.0006*band*Tr;
 float tri=gl(r-.018+.37*(a-.122),.012)*gl(a-.191,.099)*sideArm;
 float lean=gl(x-.036-.41*(y-.22),.016)*lats;
 form+=.004*gl(r-.027,.026)*gl(a-.11,.14)*sideArm+.0058*gl(x-.074-.46*(y-.223),.031)*lats;
 grooves+=.0024*tri+.002*lean+.001*gl(x-.045,.009)*Tr;
 float height=(form-grooves+.000326*fibers)*shell;
 n=bump(eye,n,height);
 float dark=.172*(1.-smoothstep(.09,.26,y))+.065*strip;
 vec3 skin=vec3(.36,.34,.31)+vec3(.035,.045,.061)*smoothstep(.62,.82,y);
 vec3 meat=mix(vec3(.344,.184,.135),vec3(.445,.219,.142),sat(under+cuff+.54*sideArm));
 meat=mix(meat,vec3(.46,.19,.092),Tr);
 meat=mix(meat,vec3(.61,.245,.101),cap);
 vec3 hot=mix(vec3(.925,.24,.053),vec3(1.09,.432,.063),midHat);
 meat=mix(meat,vec3(.979,.291,.069),litT*.92);
 meat=mix(meat,hot,litCap);
 meat=mix(meat,vec3(.72,.583,.418),lig*.72);
 meat*=1.+.25*fibers-.10*tri-.13*lean;
 meat*=1.-.10*gl(a-.17,.038)*cap;
 meat+=vec3(.036,.024,.018)*(1.-Tr);
 meat*=1.-.31*sat(valleys);
 skin=mix(skin,meat,shell*.965);
 skin=mix(skin,vec3(.064,.062,.066),1.-smoothstep(.122,.14,y));
 skin=mix(skin,vec3(.135,.173,.212),glass*.24*(1.-litCap)*shell);
 vec3 L=normalize(vec3(-.64,.78,.63)),L2=normalize(vec3(.71,.48,.454));
 float dif=sat(dot(L,n)),fill=sat(dot(n,L2));
 float nL=sat(dot(n,normalize(vec3(-.71,.46,-.45))));
 float nR=sat(dot(n,normalize(vec3(.96,.27,-.28))));
 float rim=pow(1.-sat(n.z),2.5);
 float sp1=pow(sat(dot(n,normalize(L+vec3(0,0,1)))),24.);
 float sp2=pow(sat(dot(n,normalize(L2+vec3(0,0,1)))),32.);
 float sp3=pow(sat(dot(n,normalize(vec3(.07,.78,.67)))),47.);
 vec3 c=skin*(.42+.514*dif+.324*fill+.156*n.y);
 c+=vec3(1.,.846,.687)*(.18*sp1+.08*sp3)+vec3(.876,.934,1.)*.128*sp2;
 c+=vec3(.68,.8,.872)*(.258*pow(nL,3.)+.139*rim)+vec3(1.,.665,.31)*.273*pow(nR,4.);
 c+=vec3(.157,.057,.009)*litCap*(.55+.6*midHat)+vec3(.088,.037,.009)*litT;
 c+=vec3(1.,.894,.723)*(.14*pow(sp1,3.)+.08*pow(sp2,3.))*shell;
 c*=1.-.23*gl(y-.721,.046);
 c=mix(c,c*vec3(.77,.87,.94),smoothstep(.677,.76,y));
 c*=1.-.58*dark;
 if(id<100.){
    vec3 bone=vec3(.943,.867,.706);
    float isBlade=float(id>10.8&&id<12.2);
    bone=mix(bone,vec3(.999,.857,.606),isBlade);
    c=bone*(.39+.46*dif+.28*fill+.078*n.y)*(.62+.38*factor)+.17*sp1+.12*rim;
    c+=isBlade*vec3(.084,.051,.02);
    float fade=smoothstep(1.01,1.194,y)*(1.-smoothstep(1.397,1.458,y));
    result=vec4(c,(isBlade>.5?.94:(id<5.5?.405:(id<10.9?.152:.47)))*fade);
 }else result=vec4(c,.18+.78*(litCap+litT)*shell);
}
