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
cream=(255,248,224); soft=(158,180,170); green=(154,236,183); dark=(12,26,24)
copper=(239,151,105); warm=(230,208,157)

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
    q=s(t,2.35,3.35); finale=s(t,7.0,7.9)
    # Directional studio light: velvet shadows, broad softbox and warm edge sweep.
    sh=skia.GradientShader.MakeRadial((970-327*q,290+65*finale),875,
      [col((58,82,65)),col((28,48,40)),col((7,18,17))],[0,.48,1])
    c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=sh))
    c.save()
    c.rotate(-24,680,400)
    for i in range(3):
        x=mh.lerp(820,380,q)+i*188+35*math.sin(t*.55)
        light=skia.GradientShader.MakeLinear([(x-95,0),(x+95,0)],
             [col((173,221,175),0),col((186,216,173),.035),col((186,216,173),0)])
        c.drawRect(skia.Rect.MakeLTRB(x-95,-250,x+95,970),skia.Paint(Shader=light))
    c.restore()
    # Fine ruled editorial masthead, not a wallpaper grid.
    line(c,(54,82),(1226,82),soft,.30,1)
    line(c,(54,667),(1226,667),soft,.30,1)
    c.drawCircle(54,43,5,p(green,.8))
    for x in (54,1226):
        line(c,(x,82),(x,96),soft,.4,1)
        line(c,(x,653),(x,667),soft,.4,1)

class Camera:
    def __init__(self,t):
        q=s(t,2.35,3.35)
        self.cx=mh.lerp(877,640,q)
        finale=s(t,7.0,7.9)
        self.cy=mh.lerp(mh.lerp(373,350,q),310,finale)
        self.theta=mh.lerp(mh.lerp(-.28,-.09,q),-.13,finale)+.012*math.sin(t*.6)
        self.scale=mh.lerp(mh.lerp(1.1,.94,q),1.18,finale)
        self.tilt=mh.lerp(mh.lerp(.61,.68,q),.73,finale)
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

def ring(cam,x,y,r,z,n=72):
    return [cam.proj(x+r*math.cos(i*2*math.pi/n),y+r*math.sin(i*2*math.pi/n),z) for i in range(n)]

def tray(c,cam,x,y,w,h,rgb,amount,slots,alpha=1):
    if alpha<=.001:return
    # Low-profile anodised metal presentation recess, with directional cast shadow.
    soft_shadow(c,cam,x+6,y+11,w+20,h+14,9,.8*alpha)
    prism(c,cam,x,y,w,h,15,0,mul(rgb,.42),alpha,13)
    prism(c,cam,x,y,w-2,h-2,3,15,mul(rgb,1.12),alpha,12)
    inner=clipped_rect(x,y,w-18,h-18,8)
    pts=[cam.proj(px,py,18.1) for px,py in inner]
    g=skia.GradientShader.MakeLinear([pts[0],pts[4]],
         [col(mul(rgb,.24),alpha),col(mul(rgb,.63),alpha),col(mul(rgb,.29),alpha)])
    c.drawPath(path(pts),skia.Paint(Shader=g,AntiAlias=True))
    poly(c,pts,mul(rgb,.18),alpha*.96,1.5)
    for sx,sy in slots:
        outer=ring(cam,sx,sy,43,18.2)
        center=cam.proj(sx,sy,18.2)
        shade=skia.GradientShader.MakeRadial(center,50*cam.scale,
            [col(mul(rgb,.54),alpha),col(mul(rgb,.16),alpha)])
        c.drawPath(path(outer),skia.Paint(Shader=shade,AntiAlias=True))
        poly(c,outer,mul(rgb,.92),alpha*.50,1)
        poly(c,ring(cam,sx,sy,39.7,18.3),mul(rgb,.10),alpha*.6,.85)
    # Machined recessed dividers, tiny bolt heads with slot.
    for bx in (x-w/2+10,x+w/2-10):
        for by in (y-h/2+10,y+h/2-10):
            px,py=cam.proj(bx,by,18.2)
            c.drawCircle(px,py,2.4,p(mul(rgb,1.55),alpha*.8))
            line(c,(px-1.5,py),(px+1.5,py),dark,alpha*.8,.8)
    projected_txt(c,cam,amount,x,y+h/2-8,18.4,9,cream,.42*alpha)

SRC=[((i%5-2)*112,(i//5-.5)*96) for i in range(10)]
COST=[(-278+(i%3-1)*112,137+(i//3-.5)*96) for i in range(6)]
GAIN=[(278+(i%2-.5)*112,137+(i//2-.5)*96) for i in range(4)]
def schedule(i):
    # Alternating left and right shipments. Awarded ten units remain conserved.
    order=[5,6,0,7,1,8,2,9,3,4]; return 3.48+order.index(i)*.28

def token(c,cam,x,y,z,rgb,index):
    # A sculpted medallion rather than a simple coloured key: edge, rim, specular
    # bands and inset lettering are all projected from its circular 3-D geometry.
    base_z=z+8
    shadow=ring(cam,x+z*.14,y+z*.14,44,0,40)
    poly(c,shadow,(0,7,6),.46,blur=8+z*.04)
    bot=ring(cam,x,y,41,base_z,72); top=ring(cam,x,y,41,base_z+19,72)
    for i in range(72):
        j=(i+1)%72
        if top[j][0]<top[i][0]:
            angle=(i+.5)*2*math.pi/72
            v=.43+.50*max(0,math.cos(angle-2.2))
            poly(c,[top[i],top[j],bot[j],bot[i]],mul(rgb,v),1)
    # Fine engraved reeds provide both a metallic edge and motion-readable surface.
    for i in range(72):
        j=(i+1)%72
        if top[j][0]<top[i][0]:
            line(c,cam.proj(x+41*math.cos(i*2*math.pi/72),y+41*math.sin(i*2*math.pi/72),base_z+3),top[i],mul(rgb,1.4),.36,.6)
    poly(c,ring(cam,x,y,41,base_z),mul(rgb,.23),.6,.8)
    g=skia.GradientShader.MakeLinear([cam.proj(x-42,y-38,base_z+19),cam.proj(x+42,y+38,base_z+19)],
       [col(mul(rgb,1.31)),col(rgb),col(mul(rgb,.59)),col(mul(rgb,1.15)),col(mul(rgb,.72))],[0,.31,.52,.7,1])
    c.drawPath(path(top),skia.Paint(Shader=g,AntiAlias=True))
    poly(c,top,mul(rgb,.31),1,.85)
    circle=ring(cam,x,y,36,base_z+19.15)
    poly(c,circle,mul(rgb,1.38),.93,1.1)
    inner=ring(cam,x,y,32,base_z+19.3)
    g2=skia.GradientShader.MakeLinear([inner[40],inner[5]],
        [col(mul(rgb,.85)),col(mul(rgb,1.13)),col(mul(rgb,.72))])
    c.drawPath(path(inner),skia.Paint(Shader=g2,AntiAlias=True))
    poly(c,inner,mul(rgb,.44),.88,.9)
    # Engraved denomination and index details with optical drop and catch light.
    projected_txt(c,cam,'$10',x+.35,y+.8,base_z+19.5,28,mul(rgb,1.5),.8,bold)
    projected_txt(c,cam,'$10',x,y,base_z+19.75,28,mul(rgb,.20),1,bold)
    projected_txt(c,cam,f'{index+1:02d}',x,y+22,base_z+19.8,8,mul(rgb,.28),.9,mono)
    for a in range(0,360,30):
        rr=math.radians(a)
        a0=cam.proj(x+34*math.cos(rr),y+34*math.sin(rr),base_z+19.5)
        a1=cam.proj(x+36*math.cos(rr),y+36*math.sin(rr),base_z+19.5)
        line(c,a0,a1,mul(rgb,.40),.75,.75)

def counter(c,t,x,y,label,value,rgb,alpha=1):
    text(c,label,x,y,19,rgb,alpha,mono,'center')
    text(c,'$'+str(value),x,y+71,77,rgb,alpha,bold,'center')

def frame(t):
    surface=skia.Surface(W,H); c=surface.getCanvas();background(c,t)
    # page identifiers
    text(c,'UNIT ECONOMICS',68,48,15,soft,1,mono)
    text(c,'THE ANATOMY OF A SALE  /  ILLUSTRATIVE USD',1226,48,14,soft,1,mono,'right')
    cam=Camera(t)
    q=s(t,2.35,3.35); tray_a=s(t,3.0,3.4)
    end=s(t,7.0,7.9); sy_offset=-126*q-170*end; dest_shift=-73*end
    # SOURCE tray telescopes away as the view widens. Destination trays fade in.
    tray(c,cam,0,sy_offset,575,223,(115,132,121),'REVENUE',[(x,y+sy_offset) for x,y in SRC],1-s(t,6.98,7.35))
    if tray_a>.001:
        tray(c,cam,-278,137+dest_shift,353,223,(157,95,63),'COSTS',[(x,y+dest_shift) for x,y in COST],tray_a)
        tray(c,cam,278,137+dest_shift,242,223,(98,148,109),'PROFIT',[(x,y+dest_shift) for x,y in GAIN],tray_a)
    data=[]
    for i,(sx,sy) in enumerate(SRC):
        enter=mh.spring((t+.18-i*.075)/.78)
        z=10+max(0,1-enter)*315
        if t<max(0,i*.075-.08):
            continue
        start=schedule(i); u=s(t,start,start+1.02)
        dest=COST[i] if i<6 else GAIN[i-6]
        # The arc rises above the receiving tray. Rotation in camera supplies parallax.
        x=mh.lerp(sx,dest[0],u);y=mh.lerp(sy+sy_offset,dest[1]+dest_shift,u)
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
        text(c,'01   /   REVENUE',xx,156,18,soft,intro,mono)
        amount=100
        text(c,'$'+str(amount),xx-8,316,157,cream,intro,bold)
        text(c,'One sale.',xx,376,48,cream,intro,bold)
        text(c,'Ten $10 coins.',xx,431,26,soft,intro,reg)
        text(c,'What do you actually keep?',xx,468,26,soft,intro,reg)
    if q>.01:
        title_a=s(t,2.4,3.18)
        text(c,'Where does the money go?',640,133,45,cream,title_a*(1-end),bold,'center')
        cc=10*sum(t>=schedule(i)+1.02 for i in range(6))
        gg=10*sum(t>=schedule(i)+1.02 for i in range(6,10))
        # Count visible only as the blocks physically arrive.
        counter(c,t,mh.lerp(385,311,end),mh.lerp(543,515,end),'TOTAL COSTS',cc,copper,tray_a)
        counter(c,t,mh.lerp(900,967,end),mh.lerp(543,515,end),'PROFIT',gg,green,tray_a)
        if t>6.84:
            done=s(t,6.84,7.35)
            # The empty source tray is retained as a visible record of the original sale.
            projected_txt(c,cam,'$100 ALLOCATED',0,sy_offset,18.5,19,soft,done*(1-end),bold)
    # Crossfade the question to the actual arithmetic; the objects never cut away.
    if end>0:
        text(c,'Revenue is not profit.',640,143,55,cream,end,bold,'center')
        text(c,'$100 revenue   −   $60 costs   =   $40 profit',640,191,25,soft,end,reg,'center')
        # A quantitative strip repeats the physical result without adding a card.
        total=s(t,7.78,8.55)
        xx=mh.lerp(54,54,total); yy=617
        c.drawRect(skia.Rect.MakeXYWH(xx,yy,1172*total,9),p(mul(cream,.28),end))
        c.drawRect(skia.Rect.MakeXYWH(xx,yy,703.2*total,9),p(copper,end))
        c.drawRect(skia.Rect.MakeXYWH(xx+703.2*total,yy,468.8*total,9),p(green,end))
        text(c,'60%  COSTS',54,651,16,copper,end,mono)
        text(c,'40%  PROFIT MARGIN',1226,651,16,green,end,mono,'right')
    line(c,(61,666),(1219,666),soft,.38,1)
    text(c,'10 COINS  /  $10 EACH',54,691,13,soft,1,mono)
    text(c,'REVENUE  −  TOTAL COSTS  =  PROFIT',1226,691,13,soft,1,mono,'right')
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
    raw=OUT/'sound-polished-raw.wav';wav=OUT/'sound-polished.wav'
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
            Image.fromarray(frame(t)).save(OUT/f'polished-frame-{i}.jpg',quality=94)
        return
    wav=soundtrack();dest=OUT/'Revenue-to-Profit-Polished.mp4'
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(dest)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(round(DUR*FPS)): proc.stdin.write(frame(i/FPS).tobytes())
    finally: proc.stdin.close()
    if proc.wait(): raise SystemExit('Encode failed')
    print(dest)

if __name__=='__main__':main()
