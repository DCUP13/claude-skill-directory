import row_layout as f
from row_layout import txt,rect,bar,tag,photo,stamp,stroke,dot,arrow,tracer,value,clamp,mix,ease,chapter,which,hand,far,top,BASE,CARD,GREY,DIM,MUTE,WHITE,GREEN,ORG,ICE,BLACK,Image,ImageDraw,cache,make_back,np,cv,Path,sys,json,time,sp
seqs=f.cut
nf=sum(s['n'] for s in seqs)
arms={int(q[0]):q[1:] for q in np.loadtxt(f.ASSETS/'arms.csv',skiprows=1,delimiter=',')}
start=np.array(far[1:5]);end=np.array(top[1:5]);back=np.array(far[2:6])
pull=(end-start)/30;ret=(back-end)/30;elapsed=pull+ret
xdist=hand[start,0]-hand[end,0]; rel=xdist/xdist.mean()*100
stats=[round(np.mean(elapsed)+1e-6,2),float(xdist.std()/xdist.mean()*100),float(elapsed.std()/elapsed.mean()*100)]
@cache(12)
def backpic(w):
 return make_back(2).resize((w,round(w*820/800)),Image.Resampling.LANCZOS)
def body(x,y,w):
 im=backpic(w)
 f.im.paste(im,(x,y),im)
 return lambda X,Y:(round(x+X*w/800),round(y+Y*w/800))
def section(x,y,s,col=GREEN):
 rect(x,y-15,x+6,y+15,col)
 txt(x+22,y,s,28,col,650)
def slab(x,y,w,s,bg=GREEN,fg=BASE,h=46,fs=27):
 rect(x,y,x+w,y+h,bg,7);txt(x+w/2,y+h/2,s,fs,fg,760,'c')
def caption(seq,j,custom):
 bar(60,944,1860,944,GREY)
 line=custom or next((s for cf,s in reversed(seq['cues']) if j>=cf),seq['cues'][0][1])
 size=43
 while f.mask(line,size,630).width>1760:size-=1
 txt(960,997,line,size,WHITE,630,'c')
 now=seq['src']+j
 marks=[seqs[z]['src'] for z in [0,2,3,5,7,9,12,14]]+[nf]
 for a,b in zip(marks,marks[1:]):
  l=60+1800*a/nf;r=60+1800*b/nf-7
  rect(l,1052,r,1059,GREY)
  rect(l,1052,mix(l,r,clamp((now-a)/(b-a))),1059,GREEN)
def openfilm(t,j):
 p=photo(j,(0,0,1028,936),(139,72,1053))
 k=which(j)
 tracer(p,j,far[k],top[k],far[k+1],False)
 stamp(41,43,j,'原速')
 tag(43,844,f'第 {k+1} / 6 次    '+('拉回' if j<top[k] else '还原'),GREEN if j<top[k] else ORG,30)
 x=1090
 txt(x,74,'坐姿划船',69,WHITE,860)
 txt(1860,83,'动作分析   /   训练重点',28,MUTE,560,'r')
 bar(x,152,1860,152,GREY)
 slab(x,207,127,'主练',GREEN,BASE,57,32)
 txt(x+152,237,'背阔肌',71,GREEN,860)
 orient=body(1040,323,549)
 a=orient(488,310);b=orient(549,514)
 for point,right,col,name,info in [(a,469,ORG,'中背','肩胛骨之间'),(b,674,GREEN,'背阔肌','腋下到腰背两侧')]:
  stroke([point,(point[0]+63,point[1]),(1550,right),(1591,right)],col,4,1)
  dot(point,col,10)
  txt(1610,right,name,45,col,780)
  txt(1610,right+57,info,28,WHITE,510)
  if (t<7.65 and col==GREEN) or (t>=7.65 and col==ORG):
   dot(point,col,17+3*np.sin(t*4),1)
 txt(1471,895,'肌群作用示意，颜色不代表个人发力比例',26,DIM,500,'c')
def arm4(fr):
 samples=[164,167,170,171,173,176,179,182,185,186]
 return [tuple(np.interp(fr,samples,row) for row in pair) for pair in [
 ([538,535,522,514,490,464,442,430,429,428],[493,493,493,493,495,496,503,507,507,506]),
 ([739,731,706,690,645,567,490,427,388,384],[612,618,637,644,663,687,708,723,724,721])]]
def focus(t,j):
 chapter('00','想练背阔肌，先看肘往哪里走','第 4 次  ·  低肘拉回','根据可见动作判断训练方向，无法测出实际肌肉激活')
 frame=round(value(t,[(0,164),(.44,164),(2.63,186),(4.18,186),(6.89,222),(6.90,164),(7.35,164),(10.15,186),(11.34,186)]))
 p=photo(frame,(60,143,1018,774),(175,110,1170))
 stamp(80,162,frame,'慢放' if frame!=186 else '定格')
 tracer(p,frame,164,186,222)
 if frame<=186:
  s,e=map(p,arm4(frame));stroke([s,e],GREEN,6,2)
  dot(s,GREEN,10);dot(e,ORG,14)
  tr=[p(arm4(z)[1]) for z in range(164,frame+1)]
  stroke(tr,ORG,4,1);dot(e,ORG,13)
  if frame==186:
   tag(752,451,'拉向上腹',GREEN)
   stroke([p(hand[frame]),(690,477),(752,477)],GREEN,3,1)
  elif frame<180 and t>6.8:
   arrow(p((669,756)),p((463,817)),ORG,6)
 if 6.8<t:tag(90,824,'提示  ·  肘往后裤袋方向带',ORG,28)
 x=1135
 section(x,180,'主练部位')
 txt(x,275,'背阔肌',70,GREEN,810)
 txt(x,362,'带动上臂向后',37,WHITE,630)
 ori=body(1459,149,384)
 a=ori(523,512)
 stroke([a,(a[0]-50,a[1]),(1392,455),(1357,455)],GREEN,3,1)
 dot(a,GREEN,9)
 txt(x,455,'腋下至腰背两侧',29,MUTE,540)
 bar(x,580,1855,580,GREY)
 txt(x,667,'肘保持较低的位置',45,WHITE,725)
 txt(x,755,'靠近身体向后带，手腕保持平直',34,MUTE,500)
 txt(x,858,'避免把肘刻意抬到肩高',35,ORG,620)
def dashboard(t,j):
 chapter('00','本组动作数据','6 次拉回  ·  4 次完整往返','首尾两次可能截断，统计取第 2 至 5 次')
 k=min(281,51+round(t*21))
 p=photo(k,(60,151,790,628),(179,78,1184))
 stamp(78,167,k,'0.7 倍速')
 a=which(k);tracer(p,k,far[a],top[a],far[a+1])
 txt(65,850,'第',28,MUTE,560);txt(114,847,str(a+1),54,WHITE,1)
 txt(163,851,'次',27,MUTE,570)
 for idx in range(1,5):
  x0=235+151*(idx-1)
  rect(x0,844,x0+135,856,GREY)
  rect(x0,844,x0+135*clamp((k-far[idx])/(far[idx+1]-far[idx])),856,GREEN)
 x=915
 for col,(s,v,unit) in enumerate([('平均每次','1.93','秒'),('行程变异系数','1.5','%'),('还原慢于拉回','4/4','次')]):
  xx=x+326*col
  txt(xx,185,s,30,MUTE,590)
  sw=txt(xx,281,v,78,GREEN if col==1 else WHITE,1)
  txt(xx+sw+13,296,unit,31,WHITE,580)
  if col<2:bar(xx+271,175,xx+271,315,GREY,2)
 bar(x,357,1855,357,GREY)
 txt(x,419,'手背水平位置',33,WHITE,670)
 txt(1860,420,'靠近腹部时曲线上升',26,MUTE,490,'r')
 def xx(fr):return x+940*(fr-51)/(282-51)
 def yy(fr):return 665-(1043-hand[fr][0])*.41
 for z in [0,1,2]:
  y=508+z*79;bar(x,y,x+940,y,GREY,1)
 for idx,(l,r,u) in enumerate(zip(start,end,back)):
  for aa,bb,color in [(l,r,GREEN),(r,u,ORG)]:
   pts=[(xx(fr),yy(fr)) for fr in range(aa,bb+1)]
   stroke(pts,color,4,0)
  dot((xx(r),yy(r)),GREEN,7)
  txt(xx(r),480,'0'+str(idx+2),25,MUTE,1,'c')
 bar(xx(k),497,xx(k),681,WHITE,2);dot((xx(k),yy(k)),WHITE,11)
 txt(x,729,'行程变异系数越小，四次拉回的距离越接近',29,MUTE,500)
 bar(x,780,1858,780,GREY)
 slab(x,830,159,'优先调整',ORG)
 txt(x+188,853,'收尾时稳住头和躯干',40,WHITE,710)
def torso(t,j):
 f.torso(t)
 if t>4.6:
  a,b=f.line4(164);c,d=f.line4(186)
  angle=lambda u,v:np.degrees(np.arctan2(v[0]-u[0],v[1]-u[1]))
  diff=angle(c,d)-angle(a,b)
  tag(1448,437,'比起点多后倾约 '+str(round(diff))+'°',ORG,27)
def trajectory(t,j):
 f.trajectory(t)
 rect(1220,727,1862,926,BASE)
 if t<8.50:
  txt(1246,793,'约 6.2%',48,GREEN,780)
  txt(1450,795,'上下跨度 / 水平行程',29,WHITE,590)
  txt(1246,867,'按四次拉回的画面位移计算',29,MUTE,480)
 else:
  txt(1246,789,'手腕和前臂保持一条线',38,WHITE,650)
  txt(1246,862,'按钢索的方向自然往返',30,MUTE,480)
def rangecheck(t,j):
 f.compare(t)
 rect(1132,777,1870,927,BASE)
 txt(1140,829,'最长与最短相差约 3.7%',43,GREEN,750)
 txt(1140,896,'差值按平均水平行程折算',28,MUTE,500)
def compose(seq,j):
 f.im=Image.new('RGB',(1920,1080),BASE);f.d=ImageDraw.Draw(f.im)
 k=seq['i'];t=j/30
 old={2:f.head,5:f.sequence,7:f.setup,8:f.finish}
 cue=None
 if k in old:old[k](t)
 elif k==10:cue=f.practice(t,j)
 else:
  lookup={12:openfilm,13:focus,14:dashboard,1:torso,3:trajectory,4:rangecheck}
  if k in lookup:lookup[k](t,j)
  else:late(k,t,j)
 caption(seq,j,cue)
 if k==19 and seq['n']-j<14:f.im=Image.blend(Image.new('RGB',(1920,1080),BASE),f.im,(seq['n']-j)/14)
 return f.im
def muscle_detail(t,j):
 if t<9.36:
  chapter('03','背阔肌带动上臂，中背收拢肩胛','肌群分工','箭头示意肩胛内收方向，不代表个人激活程度')
  pos=body(64,164,710)
  for x in [290,510]:
   p=pos(x,309)
   lift=10*math.sin(t*3)
   q=pos(x+(1 if x<400 else -1)*(73+lift),309)
   arrow(p,q,WHITE,5)
  a=pos(485,344);stroke([a,(647,470),(732,331),(802,331)],ORG,3,1);dot(a,ORG,11)
  b=pos(541,531);stroke([b,(702,635),(754,604),(802,604)],GREEN,3,1);dot(b,GREEN,11)
  x=829
  section(x,211,'中背    /    肩胛内收',ORG)
  txt(x,321,'中斜方肌、菱形肌',44,ORG,790)
  txt(x,399,'菱形肌位于斜方肌深层',30,MUTE,530)
  txt(x,467,'肘后移时，肩胛自然靠拢',30,WHITE,550)
  txt(x,598,'背阔肌',48,GREEN,800)
  txt(x,681,'帮助上臂向后移动',33,MUTE,560)
  ix=round(value(t,[(0,164),(2.4,186),(3.9,186),(5.73,222),(8.07,245),(9.4,245)]))
  pose=photo(ix,(1317,175,540,543),(248,100,856))
  tag(1658,196,f'慢放   {ix/30:05.2f} s',WHITE,22)
  if ix in [186,245]:arm_plot(pose,ix,False)
  rect(823,765,1856,888,CARD,12)
  txt(861,828,'还原时让肩胛随手臂前移，腰背保持稳定',38,WHITE,650)
 else:
  chapter('03','手臂参与屈肘，背部带动上臂','协同肌  ·  握法','侧面动作无法判断是否存在手臂代偿')
  ix=round(value(t,[(9.36,164),(10.92,186),(13.83,186),(16.72,222),(17.51,222)]))
  p=photo(ix,(60,146,1018,774),(199,117,1154))
  stamp(80,165,ix,'定格' if ix in [186,222] else '慢放')
  if ix in [164,186,222]:
   a,b,c=arm_plot(p,ix,False)
   dot(b,ORG,31,1)
   if t>12.5:
    stroke([b,c,p(hand[ix])],ICE,5,2)
    dot(c,ICE,12)
    stroke([c,(c[0],484),(703,484)],ICE,3,1)
    tag(703,457,'手腕平直',ICE,26)
  x=1146
  orient=body(1548,143,307)
  section(x,196,'主练')
  txt(x,280,'背阔肌',54,GREEN,760)
  txt(x,377,'中背肌群',39,ORG,685)
  bar(x,478,1858,478,GREY)
  section(x,538,'协助屈肘',ICE)
  txt(x,622,'肱二头肌、肱肌等',46,WHITE,750)
  txt(x,747,'小臂先累时，先试着减重',36,WHITE,600)
  txt(x,826,'手掌握稳，别把手腕卷向身体',32,MUTE,500)
def arm_plot(pose,i,arc=True):
 row=arms[i]
 p,q,r=[np.array(pose(z)) for z in row[:6].reshape(3,2)]
 stroke([p,q],GREEN,6,2);stroke([q,r],WHITE,6,2)
 dot(p,GREEN,11);dot(q,ORG,12);dot(r,WHITE,10)
 if arc:
  a=math.atan2(*(p-q)[::-1]);b=math.atan2(*(r-q)[::-1]);ang=(b-a+math.pi)%(math.pi*2)-math.pi
  radius=73
  stroke([q+radius*np.array([math.cos(theta),math.sin(theta)]) for theta in np.linspace(a,a+ang,70)],ORG,5,2)
 return p,q,r
def angles(t,j):
 chapter('04','近侧肘夹角变化','第 2 至 5 次  ·  肩、肘、腕三点估算','侧面二维投影受机位和衣物影响，角度只用于本组对比')
 k=0 if t<2.2 else 1 if t<4.3 else 2 if t<9.66 else 3
 for a,i in enumerate([start[k],end[k]]):
  x=60+916*a
  pose=photo(i,(x,149,884,568),(240 if a==0 else 213,223,911))
  stamp(x+563,166,i,'起点' if not a else '末端')
  p,q,r=arm_plot(pose,i)
  val=round(arms[i][-1]/10)*10
  tx,ty=(q[0]-66,q[1]-166) if not a else (q[0]+102,q[1]-169)
  tag(tx,ty,'约 '+str(val)+'°',ORG,43)
 x=62
 for n in range(4):
  slab(x+n*104,761,90,f'第 {n+2} 次',GREEN if k==n else CARD,BASE if k==n else MUTE,51,24)
 txt(1844,788,'起点约 160°    /    末端约 70°    /    变化约 90°',42,WHITE,680,'r')
 bar(60,844,1856,844,GREY)
 txt(960,892,'四次幅度相近，继续保持自然伸臂，无需追求固定角度',33,GREEN,580,'c')
def table(t,j):
 chapter('05','逐次计时与行程','第 2 至 5 次  ·  4 次完整往返','按手背换向点估算，秒数分别四舍五入')
 i=min(282,51+round(t*20));k=min(4,which(i))
 pos=photo(i,(60,153,699,560),(138,74,1182))
 stamp(76,172,i,'2/3 倍速')
 tracer(pos,i,far[k],top[k],far[k+1])
 tag(80,642,'第 '+str(k+1)+' 次   /   '+('拉回' if i<top[k] else '还原'),GREEN if i<top[k] else ORG,25)
 x=825
 xs=[891,1064,1270,1470,1732]
 rect(x,155,1860,230,CARD,7)
 for q,h in enumerate(['次数','拉回 / 秒','还原 / 秒','合计 / 秒','相对行程']):
  txt(xs[q],193,h,28,[MUTE,GREEN,ORG,WHITE,ICE][q],620,'c')
 for a in range(4):
  y=289+a*92
  if k==a+1:
   rect(x,y-35,1860,y+36,'#1A363C',5)
   rect(x,y-35,x+6,y+36,GREEN)
  for z,v in enumerate([f'0{a+2}',f'{pull[a]:.2f}',f'{ret[a]:.2f}',f'{elapsed[a]:.2f}',f'{rel[a]:.1f}%']):
   txt(xs[z],y,v,36,[WHITE,GREEN,ORG,WHITE,ICE][z],1,'c')
  bar(x,y+46,1856,y+46,GREY)
 for z,v in enumerate(['平均','0.76','1.17','1.93','100%']):
  txt(xs[z],662,v,38,[WHITE,GREEN,ORG,WHITE,ICE][z],700 if not z else 1,'c')
 bar(60,754,1857,754,GREY)
 if t<4.08: a,b='4 次还原都比拉回慢','平均还原用时约为拉回的 1.54 倍'
 elif t<8.12:a,b='第 2 次到第 5 次','还原多用约 0.13 秒'
 else:a,b='行程基本保持','相对行程以四次的平均水平位移为 100%'
 txt(64,833,a,43,GREEN,760)
 txt(822,832,b,36,WHITE,610)
def turn(t,j):
 chapter('05','末端停稳了吗？','第 4 次  ·  局部放大','终点附近取水平行程最后 5%，包含进入和离开')
 i=round(value(t,[(0,164),(2,179),(4,184),(5.61,187),(7.83,190),(9.88,198),(9.9,186),(14.4,186)]))
 p=photo(i,(60,146,924,770),(216,116,1064))
 stamp(82,166,i,'动作自检  ·  定格' if t>=9.9 else '慢放')
 tracer(p,i,164,186,222)
 if t>=9.9:
  a,b=f.line4(i)
  stroke([p(a),p(b)],GREEN,5);dot(p(a),GREEN);dot(p(b),GREEN)
  tag(547,366,'胸口别再往后移',ORG,28)
 else:
  dot(p(hand[186]),ORG,33,1)
 x=1045
 section(x,180,'四次平均    /    通过末端区域用时')
 txt(x,282,'约 0.20 秒',76,WHITE,775)
 txt(x,367,'包含减速与换向，不能当作静止时间',31,ORG,600)
 def xx(z):return 1090+(z-175)*31
 def yy(z):return 489+(hand[z,0]-hand[186,0])*1.21
 rect(xx(183.47),448,xx(189.61),741,'#453A2D',4)
 for y in [490,600,708]:bar(x+49,y,1837,y,GREY,1)
 for a,b,c in [(175,186,GREEN),(186,199,ORG)]:stroke([(xx(z),yy(z)) for z in range(a,b+1)],c,5,0)
 for z in [175,183,190,199]:
  txt(xx(z),771,f'{z/30:.2f}',23,MUTE,1,'c')
 for z in [183.47,189.61]:bar(xx(z),444,xx(z),741,ORG,2)
 if 175<=i<=199:
  bar(xx(i),465,xx(i),740,WHITE,2)
  dot((xx(i),yy(i)),GREEN,12)
 txt(xx(186.54),421,'末端区域',24,ORG,630,'c')
 txt(x+409,822,'原片时间（秒）    /    曲线越高，手离腹部越近',24,MUTE,540,'c')
 txt(x+409,886,'自检时试停半秒，再慢慢还原',38,GREEN,640,'c')
def close(t,j):
 i=round(value(t,[(0,164),(1.61,186),(2.11,186),(4.11,222),(5.51,245),(6.11,245),(8.5,282),(9.74,305),(10.25,305),(11.61,340)]))
 pos=photo(i,(0,0,985,936),(136,67,997))
 stamp(42,45,i,'变速示意')
 k=min(5,which(i));tracer(pos,i,far[k],top[k],far[k+1])
 x=1050
 section(x,91,'下一组    /    自我检查')
 txt(x,217,'轻重量试 3 次',67,WHITE,810)
 orient=body(1550,42,322)
 txt(x,315,'主练背阔肌，兼练中背',36,GREEN,645)
 for q,(label,detail) in enumerate([('稳住头和胸口','下巴轻收，收尾少后仰'),('末端停半秒','肘向后带，手腕保持平直'),('慢慢还原','自然伸臂，保持相近行程')]):
  y=459+q*143
  bar(x,y-61,1850,y-61,GREY,2)
  txt(x,y+6,str(q+1).zfill(2),34,GREEN,1)
  txt(x+72,y+4,label,39,WHITE,720)
  txt(x+365,y+5,detail,31,MUTE,520)
 txt(x,880,'连续 3 次都能停稳，再考虑加重量',35,ORG,640)
def late(k,t,j):
 return {15:angles,16:table,17:turn,18:muscle_detail,19:close}[k](t,j)
import math
