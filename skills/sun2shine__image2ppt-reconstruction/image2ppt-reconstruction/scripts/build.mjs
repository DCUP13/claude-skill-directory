// A model supplies the semantic page plan. This renderer never embeds a full slide screenshot.
import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const [input,destination]=process.argv.slice(2);
if (!input || !destination) throw Error('Usage: build.mjs plan.json draft.pptx');
const modules=process.env.RUNTIME_NODE_MODULES;
const req=createRequire(modules?path.join(modules,'_runtime.cjs'):import.meta.url);
const {Presentation,PresentationFile}=await import(pathToFileURL(req.resolve('@oai/artifact-tool')).href);
const sharp=req('sharp');
const readJSON=async f=>JSON.parse((await fs.readFile(f,'utf8')).replace(/^\uFEFF/,''));
const doc=await readJSON(input), family=doc.font||'Microsoft YaHei';
if(!doc.pages?.length) throw Error('At least one planned page required');
const deck=Presentation.create({slideSize:{width:doc.width,height:doc.height}});
const fail=(name,msg)=>{throw Error(name+' — '+msg)};
const nil={fill:'none',width:0,style:'solid'};
function commands(list){
 return list.map(([action,...v])=>{
    const [x,y]=v;
    if(action==='M') return {moveTo:{x,y}};
    if(action==='L') return {lineTo:{x,y}};
    if(action==='C') return {cubicBezTo:{x1:x,y1:y,x2:v[2],y2:v[3],x:v[4],y:v[5]}};
    if(action==='Q') return {quadBezTo:{x1:x,y1:y,x:v[2],y:v[3]}};
    if(action==='Z') return {close:{}};
    throw Error('Unknown path operation '+action);
 });
}
for(const pg of doc.pages){
 const slide=deck.slides.add(), names=new Set();
 slide.background.fill=pg.background||'#ffffff';
 let source=null;
 if(pg.source){
  const buf=await fs.readFile(path.resolve(path.dirname(input),pg.source));
  if(pg.sha256 && createHash('sha256').update(buf).digest('hex')!==pg.sha256)fail(pg.source,'image has changed');
  source=await sharp(buf).rotate().png().toBuffer();
 }
 async function draw(o){
  if(!o.name || names.has(o.name))fail(o.name,'name missing or repeated');
  names.add(o.name);
  if(o.children){
    if(o.children.length<2)fail(o.name,'group needs at least two elements');
    for(const child of o.children)await draw(child);
    return;
  }
  const [left,top,width,height]=o.box;
  if(!o.box.every(Number.isFinite)||width<=0||height<=0||left<0||top<0||
     left+width>doc.width+.01||top+height>doc.height+.01)fail(o.name,'check bounds '+o.box);
  const position={left,top,width,height,rotation:o.rotate||0};
  if(o.crop){
   if(!source)fail(o.name,'missing source');
   const [x,y,w,h]=o.crop;
   if(width*height>=.8*doc.width*doc.height)fail(o.name,'large raster, split the region or reconstruct its elements');
   const raw=await sharp(source).extract({left:x,top:y,width:w,height:h}).ensureAlpha()
     .raw().toBuffer();
   // Use the supplied pixels only. Masks remove neighboring paper and clip the requested photo.
   if(o.mask || o.ellipse){
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){
     const p=(j*w+i)*4, rgb=raw.subarray(p,p+3),lo=Math.min(...rgb), hi=Math.max(...rgb);
     let a=1;
     if(o.mask==='light')a=(lo-130)/100;
     if(o.mask==='bright')a=(rgb[0]-95)/95;
     if(o.mask==='cool')a=(rgb[2]-150)/75;
     if(o.mask==='dark')a=(205-hi)/95;
     if(o.mask==='color')a=(hi-lo-14)/44;
     if(o.mask==='nonpaper')a=(229-lo)/85;
     if(o.ellipse){
       const [cx,cy,rx,ry]=o.ellipse;
       a=Math.min(a,(1-Math.hypot((i+.5-cx)/rx,(j+.5-cy)/ry))*Math.min(rx,ry)+.5);
     }
     raw[p+3]=Math.round(raw[p+3]*Math.min(1,Math.max(0,a)));
    }
   }
   const blob=await sharp(raw,{raw:{width:w,height:h,channels:4}}).png().toBuffer();
   const picture=slide.images.add({blob,contentType:'image/png',alt:o.name,fit:'contain',position});
   picture.name=o.name;
   return;
  }
  const geo=o.path?'custom':o.shape||(o.text!==undefined?'textbox':'rect');
  const cfg={name:o.name,position,geometry:geo,fill:o.fill||'none',
     line:o.stroke?{style:'solid',fill:o.stroke,width:o.weight||1}:nil};
  if(o.radius!=null)cfg.borderRadius=o.radius;
  if(o.shadow)cfg.shadow=o.shadow;
  if(o.path)cfg.customPaths=[{width,height,commands:commands(o.path)}];
  if(o.adjust)cfg.adjustmentList=Object.entries(o.adjust).map(([name,value])=>({name,formula:'val '+value}));
  const item=slide.shapes.add(cfg);
  if(o.text!==undefined){
    const parts=typeof o.text==='string'?[{s:o.text}]:o.text;
    item.text.style={typeface:family,alignment:o.align||'center',verticalAlignment:o.valign||'middle',
      wrap:o.wrap?'square':'none',autoFit:'none',insets:0};
    item.text=[{runs:parts.map(t=>({run:t.s,style:{typeface:family,
     fontSize:(Math.round((t.px||o.px||18)*1.5)/2)+'pt',
     bold:t.bold??o.bold??false,italic:t.italic??o.italic??false,color:t.color||o.color||'#101728',
     characterSpacing:Math.round((t.tracking??o.tracking??0)*75)}})),spaceBefore:0,spaceAfter:0}];
  }
 }
 for(const node of pg.elements) await draw(node);
}
const data=await PresentationFile.exportPptx(deck);
const scratch=await fs.mkdtemp(path.join(path.dirname(path.resolve(destination)),'.image2ppt-'));
const flat=path.join(scratch,'flat.pptx');
await data.save(flat);
const helper=fileURLToPath(new URL('structure.py',import.meta.url));
const run=spawnSync(process.env.IMAGE2PPT_PYTHON||process.env.RUNTIME_PYTHON||'python',
 [helper,'group',input,flat,destination],{stdio:'inherit',windowsHide:true});
if(run.error)throw run.error;
if(run.status!==0)process.exitCode=1;

