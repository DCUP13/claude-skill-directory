#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D baseC,baseN,baseZ,musC,musN,musZ,boneC,boneN,boneZ;
uniform float glass;
uniform vec2 size;
float sat(float x){return clamp(x,0.,1.);}
float occlusion(sampler2D dmap, vec3 n, float d,float maxi){
 float sum=0.;vec2 u=vec2(.7374,.6754);
 for(int i=0;i<18;i++){
    float r=1.1+maxi*pow(float(i)*.05882,1.65);
    vec2 a=u*r;
    float dep=(d-texture(dmap,uv+a/size).r)*4000.;
    vec3 v=vec3(a,dep);float l=length(v);
    sum+=max(0.,dot(n,v/l)-.12)*(1.-smoothstep(4.,maxi*1.62,l));
    u=mat2(-.737369,.67549,-.67549,-.737369)*u;
 }
 return clamp(1.-sum*.144,.41,1.);
}
vec3 scatter(sampler2D tex,vec2 at,vec2 stepv,vec3 c){
 vec2 v=stepv;
 vec3 a=texture(tex,at+vec2(v.x,0.)).rgb+texture(tex,at-vec2(v.x,0.)).rgb;
 a+=texture(tex,at+vec2(0.,v.y)).rgb+texture(tex,at-vec2(0.,v.y)).rgb;
 return mix(c,a*.25,vec3(.219,.162,.117));
}
void main(){
 vec2 xy=uv-.5;
 float da=texture(baseZ,uv).r, dm=texture(musZ,uv).r, db=texture(boneZ,uv).r;
 vec4 A=texture(baseC,uv),B=texture(boneC,uv),M=texture(musC,uv);
 vec4 normalA=texture(baseN,uv),normalM=texture(musN,uv),normalB=texture(boneN,uv);
 vec3 bg=mix(vec3(.020,.029,.043),vec3(.169,.196,.212),exp(-4.6*dot(xy-vec2(.035,.04),xy-vec2(.035,.04))));
 bg+=vec3(.102,.11,.109)*exp(-24.*pow(abs(xy.x+.50-.26*xy.y),2.)-8.*pow(abs(xy.y-.09),2.));
 bg+=vec3(.104,.071,.039)*exp(-21.*pow(abs(xy.x-.40),2.)-13.*pow(abs(xy.y-.17),2.));
 float presence=smoothstep(.0,.86,M.a);
 float visible=presence*smoothstep(-.002,.001,(da-dm)*4.);
 vec3 rgb=bg;
 if(da<.998||visible>.01){
   vec3 n=normalize(normalA.rgb*2.-1.);
   vec3 mn=normalize(normalM.rgb*2.-1.);
   vec3 layerNormal=normalize(mix(n,mn,visible));
   vec3 skin=da<.998?A.rgb:bg;
   if(da<.998){
     float ao=occlusion(baseZ,n,da,32.);
     skin*=.24+.76*ao;
     float under=occlusion(musZ,n,da,25.);
     skin*=.63+.37*under;
   }
   vec3 deep=M.rgb;
   if(visible>.001){
     deep=scatter(musC,uv,vec2(1.63)/size,deep);
     deep*=.25+.75*occlusion(musZ,mn,dm,26.);
     deep=mix(deep,skin,.055+.064*(1.-M.a));
   }
   vec3 meat=mix(skin,deep,visible);
   float lit=normalM.a*visible;
   float d=min(da,dm);
   float thickness=clamp((db-d)*4.,0.,.28);
   float fres=pow(1.-abs(layerNormal.z),2.8);
   float capsule=glass*(1.-smoothstep(.292,.50,abs(uv.y-.536)));
   float glaze=.125+.63*capsule;
   vec3 veil=mix(meat,vec3(dot(meat,vec3(.29,.55,.16)))*vec3(.638,.87,1.028),.44*capsule);
   veil*=1.-.175*capsule;
   if(B.a>.003&&db<.99&&capsule>.001){
      vec3 bn=normalize(normalB.rgb*2.-1.);
      float ambient=occlusion(boneZ,bn,db,22.);
      vec3 bone=scatter(boneC,uv,vec2(1.12)/size,B.rgb);
      bone=bone*(.24+.76*ambient);
      float blade=normalB.a;
      float transmission=exp(-thickness*mix(5.4,2.84,blade));
      float fraction=capsule*B.a*(.418+.56*transmission)*(1.-.30*fres)*(1.-.24*lit);
      float rim=pow(1.-abs(bn.z),2.);
      bone=mix(bone*vec3(.785,.885,.967),bone,.63*blade);
      bone+=vec3(.071,.096,.098)*rim;
      bone+=vec3(.064,.032,.013)*blade;
      veil=mix(veil,bone,sat(fraction));
   }
   float edge=pow(1.-sat(abs(layerNormal.z)),3.56);
   float fres2=pow(sat(dot(layerNormal,normalize(vec3(-.29,.637,.896)))),18.);
   float shellEdge=0.;
   if(capsule>.1){
     vec2 q=vec2(.93969,.34202);
     for(int i=0;i<8;i++){
       vec2 off=q*((i%2==1)?1.58:3.44)/size;
       float neigh=min(texture(baseZ,uv+off).r,texture(musZ,uv+off).r);
       shellEdge+=smoothstep(.024,.116,(neigh-d)*4.)*.125;
       q=mat2(.7071,.7071,-.7071,.7071)*q;
     }
   }
   rgb=veil+vec3(.564,.761,.842)*glaze*(.415*edge+.103*fres2);
   rgb+=vec3(.34,.52,.61)*capsule*shellEdge;
   rgb+=vec3(.06,.018,.0025)*lit;
   rgb=rgb/(1.+.65*max(rgb-vec3(.787),vec3(0.)));
 }
 float vignette=1.-.24*smoothstep(.086,.48,dot(xy,xy));
 rgb*=vignette*(.135+.865*smoothstep(.003,.278,uv.y))*(.78+.22*smoothstep(0.,.154,1.-uv.y));
 color=vec4(rgb,1.);
}
