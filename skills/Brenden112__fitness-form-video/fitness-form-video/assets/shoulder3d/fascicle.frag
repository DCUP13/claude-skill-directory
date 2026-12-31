#version 330
in vec3 eye,nn,rest;
flat in float id0;in float factor;
uniform float highlight,trap,glass;
uniform sampler2D yarn;
layout(location=0) out vec4 paint;
layout(location=1) out vec4 aux;
float sat(float x){return clamp(x,0.,1.);}
float ga(float x,float w){float t=x/w;return exp(-t*t);}
vec3 perturb(vec3 n,float hei){
 vec3 x=dFdx(eye),y=dFdy(eye),a=cross(y,n),b=cross(n,x);
 float det=dot(x,a);
 return normalize(max(1.e-12,abs(det))*n-sign(det)*(a*dFdx(hei)+b*dFdy(hei)));
}
vec3 light(vec3 n,vec3 c,float gloss,vec3 tangent,float motion){
 vec3 key=normalize(vec3(-.53,.76,.56)),fill=normalize(vec3(.81,.38,.32));
 vec3 L=normalize(key+vec3(0.,0.,1.)),R=normalize(fill+vec3(0.,0.,1.));
 float l=pow(sat(dot(n,key)*.66+.34),1.26);
 float f=pow(sat(dot(n,fill)*.66+.34),1.21);
 float nl=pow(sat(dot(n,normalize(vec3(-.83,.33,-.32)))),3.);
 float nr=pow(sat(dot(n,normalize(vec3(.74,.46,-.37)))),4.);
 float fres=pow(1.-sat(n.z),3.1);
 float sp=pow(sat(dot(n,L)),28.)*(.37+.63*ga(dot(tangent,L),.252));
 float sp2=pow(sat(dot(n,R)),39.)*(.36+.64*ga(dot(tangent,R),.278));
 float gloss2=pow(sat(dot(n,normalize(vec3(.04,.83,.76)))),33.);
 vec3 lighting=vec3(.252,.241,.243)+vec3(.65,.63,.601)*l+vec3(.337,.33,.331)*f+.145*n.y;
 vec3 lit=c*lighting;
 lit+=gloss*(vec3(1.,.827,.719)*(.265*sp+.174*gloss2)+vec3(.883,.947,1.)*.193*sp2);
 lit+=vec3(.589,.801,1.)*(.287*nl+.124*fres)+vec3(1.,.759,.47)*.34*nr;
 lit+=c*vec3(.162,.075,.063)*(1.-l)*(.8+motion*.2);
 return lit;
}
void main(){
 vec3 n=normalize(nn); if(n.z<0.)n=-n;
 float u=rest.x,t=rest.y,b=rest.z;
 float slot=fract(b),ep=factor;
 float d=float(id0<1.5);
 float h=mix(trap,highlight,d);
 float belly=sqrt(max(0.,sin(t*3.14159265)));
 float band=smoothstep(0.,.057,u)*smoothstep(0.,.061,1.-u);
 float endgate=smoothstep(.0,.041,t)*smoothstep(.0,.049,1.-t);
 float edge=smoothstep(.0,.135,min(1.-u,u))*smoothstep(.0,.09,t)*smoothstep(.005,.177,1.-t);
 if(d>.5){
    float cut=pow(abs(u-.511)*2.,1.73)*.24;
    edge*=smoothstep(cut*.76,cut+.129,1.-t);
 }
 edge*=smoothstep(.0,.14,1.-u);
 float side=ga(u-.49,.224);
 float tendon=sat(.76*ga(t,.097)+.88*ga(t-1.,.10)+.37*ga(min(u,1.-u),.045));
 float wave=.024*sin(b*6.2831853+1.62)*sin(t*3.14159265)+.012*sin(t*5.7+u*23.)+.0037*sin(17.*t+26.*u)+.0021*sin(35.*t+12.*b);
 float strand=b+wave+sin(3.14159265*t)*(.049*sin(5.2*b)+.040*sin(2.6*b+3.44*t))+.022*ep*t;
 // Map the texture along the moving origin-insertion lines. Its features move with the geometry.
 vec2 uv=vec2(strand*.126+id0*.373,.601*t+.093*ep*sin(t*6.283)+id0*.11);
 vec4 fiber=texture(yarn,uv)-.5;
 float seg=ga(min(slot,1.-slot),.079)*belly;
 float con=clamp(ep*3.,-.65,.8);
 float pigmentation=fiber.r*.49+fiber.g*.35+fiber.b*.191+fiber.a*.135;
 float slope=texture(yarn,uv+vec2(.0008,0.)).r-texture(yarn,uv-vec2(.0008,0.)).r;
 float streak=fiber.g*.027+fiber.b*.037;
 vec3 tangent=normalize(dFdy(eye)*dFdx(u)-dFdx(eye)*dFdy(u)+vec3(1e-10));
 n=normalize(n+normalize(cross(n,tangent))*(.454*slope+streak)*(.66+.34*belly));
 float fascia=ga(min(slot,1.-slot),.023)*belly;
 float septa=ga(abs(slot-.46),.052)*(.24+.28*sin(b*4.4+1.))*belly;
 float peel=smoothstep(.50,.91,t+.25*(fiber.r+fiber.g));
 tendon=sat(tendon+.27*peel*ga(t-1.,.25)+.099*fascia+.245*septa);
 vec3 base=mix(vec3(.497,.203,.121),vec3(.64,.273,.152),d);
 vec3 warm=mix(vec3(.905,.226,.053),vec3(1.012,.411,.086),side*d);
 float focus=mix(.80+.19*ga(u-.725,.32),.56+.44*side,d);
 float intensity=h*focus;
 vec3 c=mix(base,warm,intensity);
 c=mix(c,vec3(.89,.739,.563),tendon*.73);
 c*=1.+pigmentation*(.90+.11*con)+.04*con-.165*seg-.17*(1.-band);
 c=light(n,c,1.39+.123*con,tangent,con);
 c+=vec3(.174,.053,.008)*intensity*belly;
 c+=vec3(.062,.066,.062)*(fascia*.58+septa);
 c*=.834+.166*smoothstep(.01,.12,edge);
 paint=vec4(c,edge);
 aux=vec4(n*.5+.5,.15+.84*intensity);
}
