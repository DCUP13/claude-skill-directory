import row_layout as f
def prepare(src):
    import cv2 as c,numpy as np
    from pathlib import Path
    c.setNumThreads(3)
    bg=np.loadtxt(f.ASSETS/'bg.csv',skiprows=1,delimiter=',')[:,1:]
    v=c.VideoCapture(str(src))
    Path('stills').mkdir(exist_ok=True)
    lut=np.clip((np.arange(256)-95)*1.055+98,0,255).astype(np.uint8)
    for i in range(341):
     ok,im=v.read()
     if not ok:raise ValueError(f'Cannot read frame {i} from {src}')
     dx,dy=bg[i]
     frame=c.warpAffine(im,np.float32([[1,0,-dx-100],[0,1,-dy-45]]),(1460,986),flags=c.INTER_LINEAR)
     frame=c.LUT(frame,lut)
     # Soften the margins to keep attention on the demonstrator
     for a,b,rev in [(0,225,False),(1090,1460,True)]:
      roi=frame[:,a:b];blend=np.linspace(0,1,b-a,dtype=np.float32)
      if rev:blend=blend[::-1]
      m=np.clip(blend*1.6-.42,0,1)[None,:,None]
      roi[:]=((1-m)*c.GaussianBlur(roi,(31,31),11)*.67+m*roi).astype('uint8')
     c.imwrite(f'stills/{i:03}.jpg',frame,[1,98,c.IMWRITE_JPEG_SAMPLING_FACTOR,c.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    v.release()
