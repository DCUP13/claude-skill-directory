"""Original, schematic posterior-view surface anatomy for exercise reviews.

Stage -1 highlights lateral deltoids and trapezius.
Stage 0 shows the landmarks, 1 adds the lats, 2 adds the region of
scapular retraction. Colours encode roles, never measured activation.
"""
from functools import lru_cache
from PIL import Image, ImageDraw, ImageColor, ImageOps
import numpy as np

LAT_ANCHOR = (542, 520)
MID_ANCHOR = (486, 312)

def _curve(coords, n=32):
    p=np.asarray(coords,dtype=float).reshape(-1,2)
    t=np.linspace(0.,1.,n)[:,None]
    return np.concatenate([a*(1-t)**3+3*b*(1-t)**2*t+3*c*(1-t)*t**2+d*t**3
        for a,b,c,d in (p[i:i+4] for i in range(0,len(p)-1,3))])

@lru_cache(3)
def _posterior(stage):
    S=3
    canvas=Image.new('RGBA',(800*S,820*S))
    draw=ImageDraw.Draw(canvas, 'RGBA')
    def points(coords):
        return list(map(tuple,np.rint(_curve(coords)*S).astype(int)))
    def stroke(coords,color,width=1.5):
        draw.line(points(coords),fill=color,width=round(S*width),joint='curve')
    def fill(coords,c1,c2,focus=(.5,.4),outline='#142933',width=2.2):
        pts=points(coords)
        a,b=np.min(pts,axis=0); u,v=np.max(pts,axis=0)
        w,h=int(u-a+1),int(v-b+1)
        mask=Image.new('L',(w,h))
        ImageDraw.Draw(mask).polygon([(x-a,y-b) for x,y in pts],fill=255)
        x=np.linspace(0,1,w,dtype='f')-focus[0]
        y=np.linspace(0,1,h,dtype='f')-focus[1]
        weight=np.maximum(0.,1.-(2.15*x[None,:]**2+1.75*y[:,None]**2))[:,:,None]
        c=np.asarray(ImageColor.getrgb(c1),dtype='f')
        d=np.asarray(ImageColor.getrgb(c2),dtype='f')
        tile=Image.fromarray(np.uint8(c+(d-c)*weight))
        canvas.paste(tile,(int(a),int(b)),mask)
        if outline:
            draw.line(pts+[pts[0]],fill=outline,width=round(S*width),joint='curve')
    def fibers(upper,lower,n,color,width=1.25):
        a,b=np.array(upper),np.array(lower)
        for t in np.linspace(0,1,n):
            stroke(a+t*(b-a),color,width)
    rim='#91ABB7'
    # Half body from the nape to the iliac crest. Upper arms are abducted
    # slightly for a clear view of the posterior axillary fold.
    edge=[458,149,455,182,455,205,480,222,516,246,539,253,586,267,
       641,268,688,305,698,376,701,400,700,424,706,443,
       724,487,725,546,728,568,737,611,748,633,750,653,
       753,670,750,675,754,685,762,702,771,745,772,814]
    inner=[664,814,660,769,654,732,652,707,651,689,654,677,649,672,
           629,652,629,621,624,601,616,572,612,545,611,503,
           610,490,609,477,606,466,598,526,571,574,562,606,
           547,668,536,705,561,750,566,768,567,790,570,815]
    contour=[400,144,420,145,443,147]+edge+[736,814,695,814]+inner+[515,815,464,815,400,815,399,599,399,374,400,144]
    fill(contour,'#132833','#344D5A',outline=None)
    # Elbow, triceps and long tendon.
    fill([658,680,685,656,725,655,750,679,762,711,768,759,771,812,
          746,800,700,798,667,805,662,756,648,713,658,680],
          '#142831','#405867',outline=None)
    stroke([677,684,697,716,689,742,686,773],'#5F7882',1.4)
    stroke([698,670,720,686,742,712,750,765],'#142831',2)
    fill([610,379,643,393,685,392,701,439,732,493,717,574,742,634,
          724,653,719,631,704,649,691,671,685,681,665,685,
          654,675,642,660,639,635,626,598,609,552,615,502,
          614,462,600,424,610,379],'#1D343E','#405B69')
    fill([609,383,649,395,659,446,661,494,657,546,650,554,671,629,
          659,617,635,608,624,563,610,525,608,462,609,383],
         '#152E3A','#4C6774',(.49,.47))
    fill([649,393,656,425,666,478,666,503,661,542,690,526,716,583,
          711,543,724,471,690,427,679,401,671,396,649,393],
         '#192D38','#4D6875',(.66,.39))
    stroke([632,454,637,511,624,528,648,583],'#5B7280')
    stroke([681,436,700,479,695,510,704,538],'#647D88')
    stroke([679,558,686,598,692,605,699,619],'#52707C')
    stroke([651,660,683,646,680,663,689,665],'#74909C')
    # Lumbar fascia, erectors and obliques.
    fill([406,425,472,498,502,555,523,652,532,694,547,743,546,804,
          489,797,434,796,405,805,399,702,401,552,406,425],
         '#162E39','#395662',(.38,.59),outline=None)
    stroke([413,566,408,669,419,693,443,743],'#5F7D89',2)
    stroke([431,574,444,653,449,685,467,736],'#52717D')
    stroke([451,581,466,652,474,697,502,725],'#52717D')
    fill([507,654,548,558,590,495,605,462,598,526,571,574,562,606,
          553,649,536,690,550,719,535,692,512,724,499,688,
          505,675,505,667,507,654],'#162C35','#486170',(.48,.65))
    stroke([413,782,484,771,483,709,551,729],'#6F8791',2)
    stroke([485,702,512,685,533,690,552,652],'#192F3A')
    # Rotator cuff region, teres major and minor.
    fill([464,327,523,323,576,282,626,310,617,357,586,395,547,428,
          508,446,487,457,472,458,461,415,462,370,464,327],
          '#152D36','#476470',(.48,.42))
    fibers([491,353,523,342,547,333,570,328],
           [485,413,511,398,550,381,579,340],5,'#5D7986')
    fill([486,452,542,407,566,377,592,341,613,350,618,357,617,376,
          575,398,542,416,515,445,509,448,493,453,486,452],
          '#112B37','#496371',(.64,.42))
    fill([485,463,533,424,564,408,606,366,617,375,620,390,627,399,
          584,419,573,459,485,463],'#152C37','#526D7A')
    stroke([527,440,550,421,581,408,601,387],'#69818D')
    # Posterior deltoid cap.
    fill([538,318,566,302,587,283,588,272,639,271,683,306,692,368,
          697,395,690,426,693,450,679,427,656,411,617,393,
          576,376,579,342,538,318],'#16303C','#577481',(.57,.32))
    stroke([611,283,680,308,666,387,686,416],'#263F4D',2.3)
    stroke([562,318,605,327,621,381,676,416],'#65828D')
    stroke([590,302,632,321,629,357,670,397],'#6B8794')
    stroke([592,287,645,299,649,340,667,377],'#66838D')
    if stage == -1:
        # visible lateral cap of the deltoid
        fill([598,273,647,274,687,320,694,372,697,403,691,426,694,451,
              672,421,659,399,651,365,642,333,624,292,598,273],
              '#0C8D78','#6AFFCB',(.65,.39),outline='#092C31',width=2.1)
        fibers([608,278,649,311,640,375,686,432],[638,289,688,330,684,374,691,427],6,'#27B698',1.4)
        stroke([616,280,677,305,685,375,690,407],'#9DFFDE',2)
    # Broad lat sheet converging toward the humerus.
    lat=stage>=1
    latpath=[408,483,470,452,557,454,612,394,621,426,604,483,584,521,
        550,581,545,659,505,690,478,711,467,724,454,730,
        472,688,493,641,478,615,457,581,418,560,407,530,405,517,405,495,408,483]
    fill(latpath,*(['#187568','#55E4BA'] if lat else ['#1C3440','#506F7C']),
         focus=(.61,.38),outline='#142B33',width=3)
    fibers([423,486,462,468,551,461,602,415],
           [470,585,512,569,573,502,603,435],8,'#309E89' if lat else '#365361',1.8)
    fibers([485,607,526,583,568,526,594,469],
           [487,686,515,654,557,556,580,514],5,'#26927E' if lat else '#365361',1.65)
    fibers([418,497,475,475,554,472,602,421],
           [461,566,512,545,568,489,602,430],4,'#7FE9CB' if lat else '#658291',1.15)
    stroke([415,483,474,456,558,454,611,399],'#A1FFE5' if lat else '#738F9B',2.4)
    stroke([607,453,591,522,556,548,539,623],'#63ECC5' if lat else '#78939D',2)
    # Neck and upper trapezius.
    fill([400,138,417,139,439,148,454,159,454,190,457,209,477,223,
          502,244,555,257,581,268,540,276,476,309,409,318,
          407,265,397,187,400,138],*(['#90522F','#FBB967'] if stage==-1 else ['#183039','#476371']),(.31,.58))
    stroke([439,166,444,220,470,247,550,269],'#D69258' if stage==-1 else '#718B96')
    stroke([421,166,423,226,451,259,513,273],'#64818C')
    stroke([407,195,413,244,421,255,455,270],'#60808C')
    # Lower trapezius.
    fill([406,340,443,353,471,352,507,331,474,384,463,466,409,546,
          405,521,401,409,406,340],*(['#90522F','#FBB967'] if stage==-1 else ['#183039','#4A6672']),(.30,.38))
    fibers([412,390,441,384,465,370,491,352],
           [412,512,444,463,464,395,491,355],6,'#E59D67' if stage==-1 else '#64808B')
    # Middle trapezius. The deep rhomboids are intentionally not
    # shown as a separate layer in this surface schematic.
    mid=stage>=2 or stage==-1
    fill([406,262,451,268,528,280,582,272,567,310,535,307,503,335,
          475,349,435,372,406,374,400,347,401,298,406,262],
          *(['#B76632','#FFB969'] if mid else ['#294652','#557380']),
          focus=(.42,.43),width=2.8)
    fibers([415,276,442,279,537,287,565,281],
           [415,362,447,357,473,338,505,325],8,'#D78343' if mid else '#3B5662',1.6)
    stroke([410,266,455,273,530,282,578,275],'#FFDC9E' if mid else '#708B97',2.25)
    stroke([411,321,463,320,483,313,537,303],'#FFCF89' if mid else '#6E8A94')
    stroke([411,370,458,362,495,335,503,330],'#FFCA8A' if mid else '#6E8792',1.8)
    # Silhouette accents, then mirror to keep the diagram neutral.
    stroke(edge,rim,2.4)
    stroke(inner,rim,2)
    stroke([400,190,401,323,400,493,400,710],'#132B35',3.5)
    # Occiput and ear.
    fill([453,116,472,95,487,105,479,128,475,146,469,163,457,157,
          451,152,452,130,453,116],'#183039','#415C68',outline=rim,width=2.1)
    stroke([469,128,478,99,457,121,464,148],'#1C343D',2.3)
    fill([399,19,454,19,474,63,467,108,463,139,452,156,432,169,
          421,178,406,177,399,175,389,125,389,69,399,19],
          '#132B36','#405965',(.17,.31),outline=None)
    stroke([399,19,454,19,474,63,467,108,463,139,452,156,432,169],rim,2.5)
    stroke([445,145,439,157,423,163,412,163],'#516E79',1.6)
    stroke([456,95,455,54,433,36,414,33],'#5B7783',1.5)
    half=canvas.crop((400*S,0,800*S,820*S))
    canvas.paste(ImageOps.mirror(half),(0,0))
    fade=np.clip((804-np.arange(820*S)/S)/115,0,1)
    fade=fade*fade*(3-2*fade)
    canvas.putalpha(Image.fromarray(np.uint8(np.array(canvas.getchannel('A'))*fade[:,None])))
    return canvas.resize((800,820),Image.Resampling.LANCZOS)

def make_back(stage=2):
    """Return an 800 x 820 transparent Pillow RGBA image."""
    return _posterior(int(stage)).copy()
