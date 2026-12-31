import sys, math, json, os, subprocess as sp, time
from pathlib import Path
from functools import lru_cache as cache
from PIL import Image, ImageFont, ImageDraw, ImageColor
import cv2 as cv, numpy as np
from muscles import make_back
cv.setNumThreads(2)
W,H=1920,1080
BASE='#0A171B'; CARD='#10262C'; GREY='#31464A'; DIM='#87A3A9'; MUTE='#B8CDCF'
WHITE='#F5FAF6'; GREEN='#55E4BA'; ORG='#FFB969'; ICE='#A1DBFF'; BLACK='#071114'
ASSETS=Path(__file__).resolve().parent.parent/'assets'/'row'
cut=json.loads((ASSETS/'plus.json').read_text(encoding='utf-8'))
N=sum(d['n'] for d in cut)
hand=np.loadtxt(ASSETS/'measure.csv',skiprows=1,delimiter=',')[:,1:]
far=[0,51,108,164,222,282,340]
top=[20,75,130,186,245,305]
@cache(None)
def font(size,weight):
 if os.environ.get("FORM_FONT"):
  return ImageFont.truetype(os.environ["FORM_FONT"],size)
 if weight<=2:return ImageFont.truetype('C:/Windows/Fonts/'+['arial.ttf','arialbd.ttf','bahnschrift.ttf'][weight],size)
 f=ImageFont.truetype('C:/Windows/Fonts/NotoSansSC-VF.ttf',size)
 f.set_variation_by_axes([weight])
 return f
@cache(885)
def mask(s,size,w):
 f=font(size,w)
 l,t,r,b=f.getbbox(s,anchor='lm')
 h=max(b-t,1)
 a=Image.new("L",(max(1,r-l),h))
 ImageDraw.Draw(a).text((-l,-t),s,255,font=f,anchor='lm')
 return a
def txt(x,y,s,size,color=WHITE,w=600,anc='l'):
 a=mask(str(s),size,w)
 x=round(x-a.width*{'l':0,'c':.5,'r':1}[anc]);y=round(y-a.height/2)
 if x<0 or x+a.width>W or y<0 or y+a.height>H:raise ValueError((x,y,s,size,a.width))
 im.paste(color,(x,y,x+a.width,y+a.height),a)
 return a.width
def rect(x,y,r,b,fill,radius=0):
 if r<=x or b<=y:return
 xy=tuple(map(round,(x,y,r,b)))
 if radius: d.rounded_rectangle(xy,radius,fill)
 else:d.rectangle(xy,fill)
def bar(x,y,r,b,fill,width=2):
 d.line((round(x),round(y),round(r),round(b)),fill,width)
def clamp(z):return min(1,max(0,z))
def ease(z):
 z=clamp(z);return z*z*(3-2*z)
def mix(a,b,p):return a+(b-a)*p
def lerpcol(a,b,r):
 return tuple(round(mix(x,y,r)) for x,y in zip(ImageColor.getrgb(a),ImageColor.getrgb(b)))
def value(t,arr):
 return np.interp(t,*zip(*arr))
@cache(530)
def markimg(r,c,kind):
 a=Image.new("RGBA",(8*r+16,8*r+16))
 cr=ImageDraw.Draw(a)
 if kind==0:
  cr.ellipse((4,4,8*r+11,8*r+11),BLACK)
  cr.ellipse((10,10,8*r+5,8*r+5),c)
  if r>=8:cr.ellipse((r*2+8,r*2+8,6*r+7,6*r+7),BLACK)
  if r>=11:cr.ellipse((r*3+8,r*3+8,5*r+7,5*r+7),WHITE)
 if kind==1:
  cr.ellipse((4,4,8*r+11,8*r+11),outline=BLACK,width=24)
  cr.ellipse((9,9,8*r+6,8*r+6),outline=c,width=14)
 if kind==2:cr.ellipse((8,8,8*r+7,8*r+7),fill=c)
 return a.resize((2*r+4,2*r+4),Image.Resampling.LANCZOS)
def dot(pt,c=GREEN,r=11,kind=0):
 x,y=pt;r=round(r);a=markimg(r,c,kind)
 im.paste(a,(round(x)-r-2,round(y)-r-2),a)
def stroke(pts,c=GREEN,w=5,border=2,dash=False):
 p=np.array(pts,dtype=float)
 if len(p)<2:return
 x,y=np.floor(p.min(axis=0)-w-border-3).astype(int)
 r,b=np.ceil(p.max(axis=0)+w+border+3).astype(int)
 # rasterize only the area occupied by each measured line
 a=Image.new('RGBA',((r-x)*2,(b-y)*2));dr=ImageDraw.Draw(a)
 q=(p-[x,y])*2
 for col,ww in [(BLACK,w+2*border),(c,w)]:
  if not border and col==BLACK:continue
  if not dash:dr.line(list(map(tuple,q)),col,int(ww*2),joint='curve')
  else:
   for start,end in zip(q,q[1:]):
    l=np.linalg.norm(end-start)
    if l<1:continue
    for h in np.arange(0,l,40):dr.line([tuple(start+(end-start)*h/l),tuple(start+(end-start)*min(h+22,l)/l)],col,2*ww)
 a=a.resize((r-x,b-y),Image.Resampling.BILINEAR)
 im.paste(a,(int(x),int(y)),a)
def arrow(p,q,c=GREEN,w=5):
 u=np.array(q)-p;l=np.linalg.norm(u)
 if l<12:return
 u=u/l;v=np.array([-u[1],u[0]])
 stroke([p,q],c,w)
 stroke([q-u*18+v*13,q,q-u*18-v*13],c,w)
def tag(x,y,s,c=WHITE,size=27):
 sw=mask(s,size,650).width
 rect(x,y,x+sw+38,y+size+25,BLACK,7)
 txt(x+19,y+(size+25)/2,s,size,c,650)
 return sw+38
@cache(14)
def get(i):
 return cv.imread(f'stills/{i:03}.jpg')
@cache(28)
def frame(i,w,h,l,t,cw):
 k=w/cw
 mat=np.array([[k,0,(100-l)*k],[0,k,(45-t)*k]],np.float32)
 data=cv.warpAffine(get(i),mat,(w,h),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 return Image.fromarray(cv.cvtColor(data,cv.COLOR_BGR2RGB))
def photo(i,box=(60,147,1110,772),crop=(157,86,1340)):
 x,y,w,h=box;l,t,cw=crop;k=w/cw
 im.paste(frame(i,w,h,l,t,cw),(x,y))
 def pos(pt):return (x+(pt[0]-l)*k,y+(pt[1]-t)*k)
 return pos
def stamp(x,y,fr,mode):
 tw=tag(x,y,mode,GREEN,25)
 tag(x+tw+6,y,f'原片  {fr/30:05.2f} s',WHITE,25)
def chapter(index,title,minor,extra=''):
 # horizontal rule / chapter counter
 rect(60,45,70,102,GREEN)
 txt(92,76,index,39,GREEN,1)
 txt(174,74,title,51,WHITE,780)
 txt(1860,58,'坐姿划船    /    '+minor,29,MUTE,530,'r')
 if extra:txt(1860,100,extra,24,DIM,480,'r')
def note(x,y,s1,s2,active=True,col=GREEN,num=None):
 if num:
  txt(x,y,num,30,col if active else DIM,1)
  x+=64
 else:
  rect(x,y-18,x+7,y+19,col if active else GREY)
  x+=26
 txt(x,y,s1,40,col if active else MUTE,720)
 txt(x,y+60,s2,30,WHITE if active else DIM,480)
def smallhead(x,y,s):
 txt(x,y,s,29,GREEN,600)
def tracer(pos,i,a,b,c,detail=True):
 # near hand's path after camera registration
 if i>a:
  stroke([pos(pt) for pt in hand[a:min(i,b)+1]],GREEN,6,2)
 if i>b:stroke([pos(pt) for pt in hand[b:min(i,c)+1]],ORG,5,2)
 if detail:
  dot(pos(hand[a]),WHITE,7)
  if i>=b:dot(pos(hand[b]),GREEN,9)
 dot(pos(hand[i]),GREEN,14)
def which(i):
 return max(0,min(5,int(np.searchsorted(far,i,'right')-1)))
def disc(x,y,c,n):
 dot((x,y),c,n,2)
def bigword(x,y,t1,t2,accent=GREEN):
 txt(x,y,t1,55,WHITE,790)
 txt(x,y+78,t2,55,accent,790)
def line4(i):
 f=[164,167,170,171,173,176,179,182,185,186]
 def val(row):return float(np.interp(i,f,row))
 a=val([474,473,469,467,454,436,425,417,416,417])
 b=val([410,409,408,408,411,417,422,428,426,425])
 return (a,b),(mix(536,528,(i-164)/22),mix(904,919,(i-164)/22))
def torso(t):
 chapter('01','躯干稳定性','第 4 次  ·  起点与末端','以衣领和腰侧作参考，非脊柱角度')
 i=round(value(t,[(0,164),(1.85,164),(4.6,186),(7.8,186)]))
 for k,fr in enumerate([164,i]):
  x=60+k*913
  pos=photo(fr,(x,146,887,704),(140,90,1152))
  a,b=line4(fr);a=pos(a);b=pos(b)
  stamp(x+19,166,fr,('起点' if not k else '慢放' if fr<186 else '末端'))
  if k:
   a0,b0=line4(164)
   start=(b[0]+(a0[0]-b0[0])*887/1152,b[1]+(a0[1]-b0[1])*887/1152)
   stroke([start,b],WHITE,4,1,True)
   if fr>=182:
    arrow((start[0]+1,a[1]-30),(a[0]-7,a[1]-30),ORG,4)
  col=ORG if k else GREEN
  if t>.23:
   end=tuple(np.array(b)+(np.array(a)-b)*ease((t-.23)/.75))
   stroke([b,end],col,6)
   dot(b,col,11);dot(end,col,11)
  if k==0:
   tag(x+530,376,'后衣领',GREEN)
   stroke([(a[0]+14,a[1]),(x+441,a[1]),(x+504,401),(x+530,401)],GREEN,3,1)
   tag(x+533,732,'腰侧',GREEN)
   stroke([(b[0]+12,b[1]),(x+472,b[1]),(x+504,757),(x+533,757)],GREEN,3,1)
  elif fr>=183:tag(x+475,368,'上身略向后移',ORG)
 txt(503,893,'臀部始终坐在垫上' if t<5.23 else '坐骨压稳，收尾少往后靠',33,MUTE if t<5.23 else GREEN,580,'c')
 txt(1416,893,'白色虚线为起拉时的方向',33,WHITE,540,'c')
def head(t):
 chapter('01','头颈跟着躯干走','第 5 次  ·  局部放大','对比耳朵和后衣领的相对位置')
 for k,fr in enumerate([222,245]):
  x=60+913*k;col=[GREEN,ORG][k]
  pos=photo(fr,(x,146,887,645),(253,115,663))
  stamp(x+19,166,fr,['起点','末端'][k])
  ear=pos([(465,302),(470,316)][k]);collar=pos([(476,414),(428,422)][k])
  if t>(.65 if k==0 else 4.22):
   stroke([collar,ear],col,5)
   dot(ear,col,11);dot(collar,col,11)
   stroke([(collar[0],ear[1]-60),collar],WHITE,3,1,True)
   if k:arrow((collar[0]-1,ear[1]-27),(ear[0]+7,ear[1]-27),ORG,4)
   if not k:
    stroke([pos((584,372)),(x+514,525),(x+528,525)],GREEN,3,1)
    tag(x+528,499,'下巴微扬',GREEN,28)
   else:
    tag(x+475,526,'头相对肩前探',ORG,27)
 if t<7.62:
  txt(504,864,'起拉前',38,WHITE,650,'c')
  txt(1415,864,'握把拉近时',38,WHITE,650,'c')
 else:
  txt(960,862,'看前方固定点    /    下巴轻收    /    脖子自然伸长',40,GREEN,670,'c')
def trajectory(t):
 chapter('02','运动轨迹','第 3、4 次  ·  慢放','追踪近侧手背中心，已校正镜头平移')
 i=min(222,108+round(t*10))
 k=2 if i<=164 else 3
 pos=photo(i,(60,147,1120,772),(180,94,1310))
 stamp(82,168,i,'1/3 倍速')
 a,b,c=far[k],top[k],far[k+1]
 tracer(pos,i,a,b,c)
 x=1246
 smallhead(x,205,'第 '+str(k+1)+' 次')
 bigword(x,314,'路线接近水平','拉回略向下')
 bar(x,472,1858,472,GREY)
 for q,(name,color) in enumerate([('拉回',GREEN),('还原',ORG)]):
  y=552+q*92
  p,r=(x+8,y),(x+125,y)
  if q==0:p,r=r,p
  arrow(p,r,color,5)
  txt(x+169,y,name,38,color,700)
  if (i>b)==bool(q):txt(1842,y,'进行中',28,WHITE,500,'r')
 bar(x,721,1858,721,GREY)
 txt(x,789,'手腕和前臂保持一条线',38,WHITE,650)
 txt(x,862,'按钢索的方向自然往返',30,MUTE,480)
def compare(t):
 chapter('02','每次都拉到同一个位置吗？','第 2 至 5 次  ·  拉回段','按手背在画面中的水平位移比较')
 i=round(value(t,[(0,164),(.3,164),(2.36,186),(5.2,186),(7.7,222),(9,245),(10,245)]))
 pos=photo(i,(60,147,1018,772),(168,116,1160))
 stamp(82,168,i,'慢放' if i not in [186,245] else '定格')
 cols=[ICE,'#F6F9F7',GREEN,ORG]
 for q in range(4):
  a,b=far[q+1],top[q+1]
  p=clamp((t-.19*q)/1.56);end=round(mix(a,b,p))
  if p>0:
   stroke([pos(pt) for pt in hand[a:end+1]],cols[q],4,1)
   dot(pos(hand[end]),cols[q],6,2)
 if t>2.34:
  dot(pos((666,666)),GREEN,41,1)
  stroke([pos((666,616)),pos((701,517)),pos((808,517))],GREEN,3,1)
  tag(pos((808,517))[0],pos((808,517))[1]-26,'上腹附近',GREEN)
 x=1140
 smallhead(x,197,'水平行程    /    各次相对于均值')
 lens=[hand[far[k],0]-hand[top[k],0] for k in range(1,5)]
 avg=np.mean(lens)
 for q in range(4):
  y=314+q*105;col=cols[q]
  txt(x,y,f'0{q+2}',34,col,1)
  p=ease((t-q*.19)/1.56)
  bar(x+85,y,x+520,y,GREY,4)
  left=x+520-411*(lens[q]/avg)*p
  bar(left,y,x+520,y,col,9)
  dot((left,y),col,8,2)
  txt(1848,y,f'{lens[q]/avg:.2f} ×',36,WHITE,1,'r')
 bar(x+109,265,x+109,688,DIM,2)
 txt(x+109,720,'均值',25,MUTE,500,'c')
 bar(x,769,1855,769,GREY)
 txt(x,834,'落点一致，保持这个幅度',40,GREEN,700)
 txt(x,892,'末端不用靠后仰来增加距离',29,MUTE,500)
def arm(pose,fr,col=GREEN,nodes=True):
 # Manually placed arm references in the stabilized side projection
 table={164:((515,489),(746,611)),171:((501,491),(693,644)),176:((460,497),(568,688)),186:((405,501),(388,724)),222:((516,492),(752,611)),245:((411,504),(393,724))}
 a,b=table[fr];p,q,r=pose(a),pose(b),pose(hand[fr])
 stroke([p,q],col,6,2)
 stroke([q,r],WHITE,5,2)
 if nodes:
  dot(p,col,10);dot(q,ORG,13);dot(r,WHITE,9)
 return p,q,r
def sequence(t):
 chapter('03','发力顺序','第 4 次  ·  起拉后的 0.40 秒','肩、肘为体表估计点，连线显示动作方向')
 for k,fr in enumerate([164,171,176]):
  x=60+607*k
  pos=photo(fr,(x,218,586,493),(247,116,890))
  tag(x+365,234,f'原片  {fr/30:05.2f} s',WHITE,24)
  txt(x+8,173,['起拉','经过 0.23 秒','经过 0.40 秒'][k],32,(WHITE if t<k*1.56 else GREEN),690)
  if t>=.32+1.51*k:
   p,q,r=arm(pos,fr)
   if k>=1:
    ref=pos((746,611))
    stroke([ref,(ref[0],q[1]+51)],WHITE,3,1,True)
    if ref[0]-q[0]>25:arrow((ref[0],q[1]+41),(q[0]-2,q[1]+41),ORG,4)
   rect(x,711,x+586,717,GREEN)
  else:rect(x,711,x+586,717,GREY)
 for k,(s,color) in enumerate([('上臂向后移动',GREEN),('肘部开始弯曲',ORG),('两者相伴发生',WHITE)]):
  x=60+k*607
  txt(x+293,787,s,38,color,700,'c')
 if t>7.14: txt(960,887,'动作先后可以观察，肌肉激活先后无法从侧面视频确认',31,MUTE,520,'c')
 else:txt(960,887,'把注意力放在肘向后走，手只需要握稳',33,MUTE,550,'c')
def setup(t):
 chapter('04','起始姿势','第 4、5 次  ·  还原至起点','画面未拍全脚部，脚位仅为练习提示')
 i=round(value(t,[(0,195),(2.13,222),(6.75,222),(7.85,245),(10.67,282),(11.59,282)]))
 pos=photo(i,(60,147,1110,772),(169,69,1370))
 stamp(82,168,i,'起点' if i in [222,282] else '慢放')
 if i==222 and t<3.73:
  arm(pos,i)
  tag(674,463,'手臂接近伸直',GREEN)
 if 3.73<=t<6.76:
  p=pos((642,758));dot(p,GREEN,11)
  stroke([p,pos((815,820)),pos((879,820))],GREEN,3,1)
  tag(pos((879,820))[0],pos((879,820))[1]-26,'腹部收紧',GREEN)
  p=pos((564,950))
  arrow((p[0],p[1]-82),p,ORG,5)
 if 8.0<t:
  arrow(pos((446,460)),pos((446+148*ease((t-8)/2.4),460)),GREEN,5)
  tag(702,403,'肩胛自然前移',GREEN)
 x=1234
 smallhead(x,198,'起拉前的三个检查点')
 rows=[('手臂伸长','肘自然打开，手腕平直'),('坐稳再拉','踩稳踏板，膝微屈，腹部收紧'),('肩胛自然前移','上身保持原角度，别弓腰前探')]
 for q,(s,u) in enumerate(rows):
  y=326+218*q
  bar(x,y-75,1852,y-75,GREY)
  note(x,y,s,u,q==int(t>=3.65)+int(t>=7.53),GREEN,f'0{q+1}')
def finish(t):
 chapter('04','动作幅度与末端控制','第 4 次  ·  拉回与换向','停顿是控制练习，原片末端换向较快')
 i=round(value(t,[(0,171),(1.35,186),(3.78,186),(5.74,209),(5.77,164),(7.57,186),(8.07,186),(10.37,222)]))
 pos=photo(i,(60,147,1110,772),(175,86,1330))
 stamp(82,168,i,'定格' if i==186 else '慢放')
 if i==186:
  if t<5.76:
   p,q,r=arm(pos,i)
   stroke([(q[0]-9,q[1]+7),(q[0]-58,747),(q[0]-58,775)],ORG,3,1)
   tag(97,770,'肘略过躯干',ORG,25)
   tag(747,536,'握把靠近上腹',GREEN)
   stroke([r,(698,562),(747,562)],GREEN,3,1)
  else:
   dot(pos(hand[186]),GREEN,37,1)
   a,b=line4(186);stroke([pos(a),pos(b)],GREEN,5)
   dot(pos(a));dot(pos(b))
 else:tracer(pos,i,164,186,222)
 x=1233
 smallhead(x,203,'你的收尾')
 txt(x,308,'幅度已经够了',55,WHITE,780)
 txt(x,394,'到达上腹就开始还原',34,MUTE,490)
 bar(x,479,1856,479,GREY)
 txt(x,551,'下一组试试',30,ORG,640)
 txt(x,680,'0.5',119,ORG,1)
 txt(x+202,698,'秒',44,ORG,700)
 txt(x+305,695,'短停',44,WHITE,680)
 bar(x,776,1856,776,GREY,6)
 if t>=7.57:rect(x,773,mix(x,1856,clamp((t-7.57)/.5)),779,ORG)
 txt(x,851,'保持胸口位置，肩膀放松',35,WHITE,520)
def practice(t,j):
 chapter('06','跟着节拍练两次','练习节奏  ·  变速回放','按原片调速并加入停顿，只示范节拍')
 m=j-cut[14]['beat']
 q=max(0,min(1,m//105))
 r=max(0,min(105,m-q*105))
 a,b,c=far[q+3],top[q+3],far[q+4]
 if m<0:i=164
 else:i=round(value(r,[(0,a),(30,b),(45,b),(105,c)]))
 pos=photo(i,(60,147,1098,772),(154,72,1322))
 stamp(82,168,i,'节拍示范')
 tracer(pos,i,a,b,c)
 x=1234
 smallhead(x,206,'节拍练习   /   '+('准备' if m<0 else ('完成' if m>=210 else f'第 {q+1} 次')))
 k=-1 if m<0 else 0 if r<30 else 1 if r<45 else 2 if r<105 else 3
 stages=[('拉回','1 秒',GREEN),('停住','0.5 秒',ICE),('还原','2 秒',ORG)]
 if k<0:
  txt(x,335,'先听节拍',72,WHITE,760)
 elif k==3:txt(x,335,'完成',72,GREEN,760)
 else:
  txt(x,335,stages[k][0],89,stages[k][2],820)
  txt(1842,350,stages[k][1],56,WHITE,680,'r')
 for z,(name,val,col) in enumerate(stages):
  y=569+z*118
  txt(x,y,name,41,col if k==z or k<0 else MUTE,680)
  txt(1840,y,val,37,col if k==z or k<0 else MUTE,600,'r')
  mark=x+622*clamp((r-[0,30,45][z])/[30,15,60][z])
  rect(x,y+44,x+622,y+51,GREY)
  rect(x,y+44,mark,y+51,col)
  if k==z:dot((mark,y+48),col,10,2)
 for z,(a0,b0) in enumerate([(0,30),(30,45),(45,105)]):
  l=x+622*a0/105;r1=x+622*b0/105-5
  rect(l,444,r1,463,stages[z][2])
 if m>=0:
  dot((x+622*r/105,453),WHITE,14)
 if m>=-5:return ['稳住坐姿，准备拉回','肘向后带，躯干稳住','停半秒，头别往前探','慢慢伸臂，控制还原','完成两次'][k+1]
def encode(path,render,first=0,end=16):
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','30','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-threads','5','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',path]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 start=time.time()
 try:
  for seq in cut[first:end]:
   for j in range(seq["n"]):
    pic=render(seq,j)
    p.stdin.write(pic.tobytes())
   print(seq['i'],round(time.time()-start,2),flush=True)
 finally:
  p.stdin.close()
  code=p.wait()
  if code:raise RuntimeError('encoder failure')
