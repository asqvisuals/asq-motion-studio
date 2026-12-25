"""Revenue to Profit — an original, illustrated business explainer.

Every bar represents $10. $100 sales - $60 total costs = $40 profit.
Values are hypothetical, not financial guidance. All geometry is procedural.
"""
import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import skia
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from asq_motion_studio import motion_helpers as mh
from asq_motion_studio import audio_engine as ae

P = Path(__file__).parent
OUT = P / 'output'
OUT.mkdir(exist_ok=True)
W,H,FPS,DUR=1280,720,30,9.6
bold,_=mh.load_typeface('ASQ_FONT_BOLD', ('segoeuib.ttf','arialbd.ttf'))
reg,_=mh.load_typeface('ASQ_FONT_REG', ('segoeui.ttf','arial.ttf'))
mono,_=mh.load_typeface('ASQ_FONT_MONO', ('consola.ttf','cour.ttf'))
grain=mh.make_paper_grain(H,W,2,812)
cream=(242,242,218); soft=(165,189,169); green=(177,239,173); dark=(14,30,27)
copper=(224,151,107); warm=(220,215,190)

def clamp(t): return min(1.,max(0.,t))
def s(t,a,b): return mh.smoothstep(t,a,b)
def col(rgb,a=1): return skia.Color(*[round(clamp(v/255)*255) for v in rgb],round(255*clamp(a)))
def mul(rgb,v): return tuple(int(min(255,c*v)) for c in rgb)
def interp(a,b,t): return tuple(mh.lerp(v,w,t) for v,w in zip(a,b))
def p(rgb,a=1,w=None,blur=0):
    pt=skia.Paint(Color=col(rgb,a),AntiAlias=True)
    if w is not None:
        pt.setStyle(skia.Paint.kStroke_Style);pt.setStrokeWidth(w);pt.setStrokeCap(skia.Paint.kRound_Cap);pt.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: pt.setImageFilter(skia.ImageFilters.Blur(blur,blur))
    return pt
def path(pts,close=True):
    pp=skia.Path();pp.moveTo(*pts[0])
    for pt in pts[1:]: pp.lineTo(*pt)
    if close:pp.close()
    return pp
def poly(c,pts,rgb,a=1,w=None,blur=0): c.drawPath(path(pts),p(rgb,a,w,blur))
def line(c,a,b,rgb,a1=1,w=1):
    c.drawLine(*a,*b,p(rgb,a1,w))
def text(c,st,x,y,size,rgb=cream,alpha=1,face=bold,align='left'):
    f=skia.Font(face,size)
    f.setSubpixel(True)
    ww=f.measureText(st)
    if align=='right':x-=ww
    elif align=='center':x-=ww/2
    c.drawString(st,x,y,f,p(rgb,alpha))
    return ww
def reveal(c,st,x,y,size,t,rgb=cream,face=bold):
    a=mh.expo_out(t/.6)
    f=skia.Font(face,size); w=f.measureText(st)
    c.save();c.clipRect(skia.Rect.MakeXYWH(x-3,y-size-5,w+8,(size*1.4)*a))
    text(c,st,x,y+12*(1-a),size,rgb,1,face);c.restore()

def background(c,t):
    sh=skia.GradientShader.MakeRadial((850-180*s(t,2.3,5.0),315+30*math.sin(t*.45)),850,
      [col((50,76,58)),col((20,39,32)),col((9,21,20))],[0,.55,1])
    c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=sh))
    # Engraved drafting grid recedes with the camera, not a static slide texture.
    for i in range(-15,33):
        x=i*64-23*t
        line(c,(x,H),(x+280,-5),(170,200,169),.047,1)
    for i in range(5):
        y=160+i*126+5*math.sin(t*.5)
        line(c,(0,y),(W,y),(170,200,169),.046,1)
    # framing marks borrowed from editorial print layouts
    for x in (42,W-42):
        for y in (38,H-38):
            dx=14 if x<100 else -14; dy=14 if y<100 else -14
            line(c,(x,y),(x+dx,y),soft,.6,1)
            line(c,(x,y),(x,y+dy),soft,.6,1)

class Camera:
    def __init__(self,t):
        q=s(t,2.35,3.35)
        self.cx=mh.lerp(877,640,q)
        self.cy=mh.lerp(373,350,q)
        self.theta=mh.lerp(-.28,-.09,q)+.012*math.sin(t*.6)
        self.scale=mh.lerp(1.1,.94,q)
        self.tilt=mh.lerp(.61,.68,q)
        self.cs=math.cos(self.theta); self.sn=math.sin(self.theta)
    def proj(self,x,y,z=0):
        return self.cx+self.scale*(self.cs*x-self.sn*y),self.cy+self.scale*(self.tilt*(self.sn*x+self.cs*y)-z)

def clipped_rect(x,y,w,h,r):
    return [(x-w/2+r,y-h/2),(x+w/2-r,y-h/2),(x+w/2,y-h/2+r),(x+w/2,y+h/2-r),
            (x+w/2-r,y+h/2),(x-w/2+r,y+h/2),(x-w/2,y+h/2-r),(x-w/2,y-h/2+r)]

def prism(c,cam,x,y,w,h,depth,z,rgb,alpha=1,bevel=7,stroke=True):
    xy=clipped_rect(x,y,w,h,bevel)
    low=[cam.proj(*pt,z) for pt in xy]; high=[cam.proj(*pt,z+depth) for pt in xy]
    # The front-facing edges of the projected convex top create the extruded sides.
    for i in range(8):
        j=(i+1)%8
        if high[j][0]<high[i][0]-.001:
            shade=.50+.15*abs(high[j][1]-high[i][1])/max(1,abs(high[j][0]-high[i][0]))
            poly(c,[high[i],high[j],low[j],low[i]],mul(rgb,min(.72,shade)),alpha)
            if stroke:line(c,low[i],low[j],mul(rgb,.30),alpha*.85,1.0)
    g=skia.GradientShader.MakeLinear([high[0],high[4]],
       [col(mul(rgb,1.10),alpha),col(rgb,alpha),col(mul(rgb,.87),alpha)])
    c.drawPath(path(high),skia.Paint(Shader=g,AntiAlias=True))
    if stroke:
        poly(c,high,mul(rgb,.54),alpha*.8,1)
        line(c,high[0],high[1],mul(rgb,1.25),alpha*.8,1.3)
    return high

def projected_txt(c,cam,st,x,y,z,size,rgb,a=1,face=mono):
    c.save()
    px,py=cam.proj(x,y,z)
    # Use the plane basis so engraving lies horizontally on the object.
    mat=skia.Matrix()
    mat.setAll(cam.scale*cam.cs,-cam.scale*cam.sn,px,
               cam.scale*cam.tilt*cam.sn,cam.scale*cam.tilt*cam.cs,py,
               0,0,1)
    c.concat(mat)
    text(c,st,0,size*.32,size,rgb,a,face,'center')
    c.restore()

def soft_shadow(c,cam,x,y,w,h,z=0,a=.4):
    pts=[cam.proj(px+z*.53,py+z*.22,0) for px,py in clipped_rect(x,y,w,h,9)]
    poly(c,pts,(0,9,8),a,blur=10+z*.05)

def tray(c,cam,x,y,w,h,rgb,amount,slots,alpha=1):
    if alpha<=.001:return
    soft_shadow(c,cam,x,y,w+16,h+12,7,.5*alpha)
    prism(c,cam,x,y,w,h,10,0,rgb,alpha,9)
    inner=clipped_rect(x,y,w-18,h-20,6)
    pts=[cam.proj(px,py,10.08) for px,py in inner]
    poly(c,pts,mul(rgb,.57),alpha*.97)
    poly(c,pts,mul(rgb,.3),alpha*.9,1.2)
    for sx,sy in slots:
        ps=[cam.proj(px,py,10.1) for px,py in clipped_rect(sx,sy,101,83,7)]
        poly(c,ps,mul(rgb,.48),alpha*.88)
        poly(c,ps,mul(rgb,.90),alpha*.40,1.0)
        for xx,yy in [(sx-43,sy-32),(sx+43,sy+32)]:
            a=cam.proj(xx,yy,10.6);c.drawCircle(*a,1.4,p(mul(rgb,1.4),alpha*.55))
    # four corner bolt heads and engraved machine marks
    for bx in (x-w/2+9,x+w/2-9):
        for by in (y-h/2+9,y+h/2-9):
            cx,cy=cam.proj(bx,by,10.6);c.drawCircle(cx,cy,2.2,p(mul(rgb,1.45),alpha*.9))
    projected_txt(c,cam,amount,x,y+h/2-9,10.7,8,soft,.7*alpha)

SRC=[((i%5-2)*112,(i//5-.5)*96) for i in range(10)]
COST=[(-278+(i%3-1)*112,137+(i//3-.5)*96) for i in range(6)]
GAIN=[(278+(i%2-.5)*112,137+(i//2-.5)*96) for i in range(4)]
def schedule(i):
    # Alternating left and right shipments. Awarded ten units remain conserved.
    order=[5,6,0,7,1,8,2,9,3,4]; return 3.48+order.index(i)*.28

def token(c,cam,x,y,z,rgb,index):
    soft_shadow(c,cam,x,y,100,82,z,.4)
    hi=prism(c,cam,x,y,92,74,20,z,rgb,1,9)
    # A narrow inset bevel and engraved denomination on the near face.
    inset=[cam.proj(px,py,z+20.2) for px,py in clipped_rect(x,y,82,64,6)]
    poly(c,inset,mul(rgb,1.23),.70,1.1)
    inner=[cam.proj(px,py,z+20.5) for px,py in clipped_rect(x,y,72,54,5)]
    poly(c,inner,mul(rgb,.68),.35,1)
    projected_txt(c,cam,'10',x,y,z+20.65,32,mul(rgb,.32),1,bold)
    # serial is intentionally subtle but readable at close scale.
    projected_txt(c,cam,f'{index+1:02d}',x+29,y+24,z+20.66,8,mul(rgb,.54),1,mono)
    for yy in (y-25,y+25):
        a=cam.proj(x-25,yy,z+20.4); b=cam.proj(x-15,yy,z+20.4)
        line(c,a,b,mul(rgb,.55),.65,.7)

def counter(c,t,x,y,label,value,rgb,alpha=1):
    text(c,label,x,y,19,rgb,alpha,mono,'center')
    text(c,'$'+str(value),x,y+71,77,rgb,alpha,bold,'center')

def frame(t):
    surface=skia.Surface(W,H); c=surface.getCanvas();background(c,t)
    # page identifiers
    text(c,'UNIT ECONOMICS',61,65,14,soft,1,mono)
    text(c,'ILLUSTRATIVE EXAMPLE  /  USD',1219,65,14,soft,1,mono,'right')
    line(c,(61,79),(1219,79),soft,.3,1)
    cam=Camera(t)
    q=s(t,2.35,3.35); tray_a=s(t,3.0,3.4)
    sy_offset=-126*q; end=s(t,7.05,7.65)
    # SOURCE tray telescopes away as the view widens. Destination trays fade in.
    tray(c,cam,0,sy_offset,575,223,(96,112,92),'INCOME',[(x,y+sy_offset) for x,y in SRC],1)
    if tray_a>.001:
        tray(c,cam,-278,137,353,223,(132,83,61),'COST',COST,tray_a)
        tray(c,cam,278,137,242,223,(76,118,81),'PROFIT',GAIN,tray_a)
    data=[]
    for i,(sx,sy) in enumerate(SRC):
        enter=mh.spring((t+.18-i*.075)/.78)
        z=10+max(0,1-enter)*315
        if t<max(0,i*.075-.08):
            continue
        start=schedule(i); u=s(t,start,start+1.02)
        dest=COST[i] if i<6 else GAIN[i-6]
        # The arc rises above the receiving tray. Rotation in camera supplies parallax.
        x=mh.lerp(sx,dest[0],u);y=mh.lerp(sy+sy_offset,dest[1],u)
        z+=math.sin(math.pi*u)*45
        if t>=start+1.02:z=10+4*math.exp(-(t-start-1.02)*14)*abs(math.sin((t-start-1.02)*38))
        rgb=interp(warm,copper if i<6 else green,s(t,start+.2,start+.86))
        depth=cam.sn*x+cam.cs*y
        data.append((depth,z,x,y,rgb,i))
    for depth,z,x,y,rgb,i in sorted(data,key=lambda a:(a[0]+a[1]*.05)):
        token(c,cam,x,y,z,rgb,i)
    # Left opening type: the title moves into the shared header rather than adding slides.
    intro=1-s(t,2.0,2.45)
    if intro>0.01:
        xx=62-38*(1-intro);
        text(c,'THE SALE',xx,159,19,soft,intro,mono)
        amount=100
        text(c,'$'+str(amount),xx-10,315,144,cream,intro,bold)
        text(c,'Revenue',xx,368,46,cream,intro,bold)
        text(c,'Ten $10 units.',xx,425,25,soft,intro,reg)
        text(c,'Not all of it is yours.',xx,461,25,soft,intro,reg)
    if q>.01:
        title_a=s(t,2.4,3.18)
        text(c,'Where does the money go?',640,133,45,cream,title_a*(1-end),bold,'center')
        cc=10*sum(t>=schedule(i)+1.02 for i in range(6))
        gg=10*sum(t>=schedule(i)+1.02 for i in range(6,10))
        # Count visible only as the blocks physically arrive.
        counter(c,t,385,543,'TOTAL COSTS',cc,copper,tray_a)
        counter(c,t,900,543,'PROFIT',gg,green,tray_a)
        if t>6.84:
            done=s(t,6.84,7.35)
            # The empty source tray is retained as a visible record of the original sale.
            projected_txt(c,cam,'$100 ALLOCATED',0,sy_offset,10.8,19,soft,done,bold)
    # Crossfade the question to the actual arithmetic; the objects never cut away.
    if end>0:
        text(c,'$100  −  $60  =  $40',640,133,48,cream,end,bold,'center')
        text(c,'Revenue is not profit.',640,651,32,cream,end,bold,'center')
    line(c,(61,666),(1219,666),soft,.38,1)
    text(c,'10 UNITS  /  $10 EACH',61,691,14,soft,1,mono)
    text(c,'REVENUE − TOTAL COSTS = PROFIT',1219,691,14,soft,1,mono,'right')
    return mh.apply_grain(mh.surface_to_rgb(surface),grain)

def soundtrack():
    n=round(DUR*ae.SR)
    mix=np.zeros((n,2),np.float64)
    # Unique original score: broad, warm harmonics and precise metallic foley.
    mix=ae.mix_stereo(mix,ae.synth_chord_pad(4.0,(82.41,123.47,164.81,246.94),.37),0)
    mix=ae.mix_stereo(mix,ae.synth_chord_pad(4.6,(98,146.83,196,246.94),.36),2.8)
    mix=ae.mix_stereo(mix,ae.synth_chord_pad(4.3,(73.42,146.83,220,293.66),.42),6.5)
    mix=ae.mix_stereo(mix,ae.synth_impact(.58,.48,90),.12)
    for i in range(10):
        mix=ae.mix_stereo(mix,ae.synth_mechanical_click(12+i,.20),.50+i*.075,-.5+i*.1)
        mix=ae.mix_stereo(mix,ae.synth_riser(.4,140+11*i,280+20*i,.15),schedule(i)+.13,(-.55 if i<6 else .55))
        mix=ae.mix_stereo(mix,ae.synth_impact(.26,.27,51+i),schedule(i)+1.02,(-.6 if i<6 else .6))
    mix=ae.mix_stereo(mix,ae.synth_impact(.8,.53,101),7.15)
    fade=np.minimum(1,np.arange(n)/(ae.SR*.03))*np.minimum(1,(n-np.arange(n))/(ae.SR*.35))
    mix*=fade[:,None]
    raw=OUT/'sound-raw.wav';wav=OUT/'sound.wav'
    sf.write(raw,mix/max(1,np.max(np.abs(mix))),ae.SR,subtype='PCM_24')
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-af','loudnorm=I=-15:TP=-2.5:LRA=8','-ar','48000','-ac','2',str(wav)],check=True)
    return wav

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--stills',action='store_true')
    args=parser.parse_args()
    if args.stills:
        from PIL import Image
        for i,t in enumerate([.3,1.6,3.6,4.7,6.4,8.4]):
            Image.fromarray(frame(t)).save(OUT/f'frame-{i}.jpg',quality=94)
        return
    wav=soundtrack();dest=OUT/'Revenue-to-Profit.mp4'
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(dest)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(round(DUR*FPS)): proc.stdin.write(frame(i/FPS).tobytes())
    finally: proc.stdin.close()
    if proc.wait(): raise SystemExit('Encode failed')
    print(dest)

if __name__=='__main__':main()
