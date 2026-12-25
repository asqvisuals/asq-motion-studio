"""Original educational animation: a four-slot external Geneva drive.

Kinematics are computed from the crank pin position, not a visual easing.
Illustrative component profiles, not a manufacturing drawing.
Run with Python 3.12, repo requirements and ffmpeg/ffprobe.
"""
import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import skia
import soundfile as sf

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from asq_motion_studio import motion_helpers as mh
from asq_motion_studio import audio_engine as ae

OUT = P / "output"
OUT.mkdir(exist_ok=True)
W, H, FPS, DURATION = 1280, 720, 30, 11.4
CYCLE = 3.72
D = 330.0
R = D / math.sqrt(2)
WHEEL_R = R + 4.0
LOCK_R = 157.0
PIN_R = 13.0
PAPER = (239, 232, 216)
INK = (31, 38, 40)
MUTED = (90, 101, 99)
SILVER = (179, 194, 188)
ORANGE = (198, 65, 30)
GOLD = (242, 145, 63)
WHITE = (252, 246, 224)
BLUE = (53, 91, 103)
FACE, _ = mh.load_typeface("ASQ_FONT_BOLD", ("arialbd.ttf", "segoeuib.ttf"))
REG, _ = mh.load_typeface("ASQ_FONT_REG", ("arial.ttf", "segoeui.ttf"))
MONO, _ = mh.load_typeface("ASQ_FONT_MONO", ("consola.ttf", "arial.ttf"))
GRAIN = mh.make_paper_grain(H, W, 3, 85)

def clamp(x): return min(1.0, max(0.0, x))
def col(rgb, a=1): return skia.Color(*rgb, int(255 * clamp(a)))
def paint(rgb, a=1, stroke=None):
    p = skia.Paint(Color=col(rgb, a), AntiAlias=True)
    if stroke is not None:
        p.setStrokeWidth(stroke)
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def line(c, a, b, rgb=INK, alpha=1, w=1):
    c.drawLine(*a,*b,paint(rgb,alpha,w))
def text(c,s,x,y,sz,rgb=INK,face=REG,alpha=1,align='left'):
    f=skia.Font(face,sz); width=f.measureText(s)
    if align=='right': x-=width
    if align=='center': x-=width/2
    c.drawString(s,x,y,f,paint(rgb,alpha))
def circle(c,x,y,r,rgb,alpha=1,stroke=None):
    c.drawCircle(x,y,r,paint(rgb,alpha,stroke))
def ring(c,x,y,r,rgb,alpha=1,w=1):
    circle(c,x,y,r,rgb,alpha,w)
def pt(r,deg): a=math.radians(deg); return r*math.cos(a),r*math.sin(a)
def pathcircle(x,y,r):
    p=skia.Path();p.addCircle(x,y,r);return p
def arc(c,x,y,r,start,sweep,rgb=INK,alpha=1,w=1):
    c.drawArc(skia.Rect.MakeLTRB(x-r,y-r,x+r,y+r),start,sweep,False,paint(rgb,alpha,w))
def gradient_path(c,path,points,colors):
    shader=skia.GradientShader.MakeLinear(points,[col(rgb) for rgb in colors])
    c.drawPath(path,skia.Paint(Shader=shader,AntiAlias=True))
def poly(c,pts,rgb,a=1):
    p=skia.Path();p.moveTo(*pts[0])
    for v in pts[1:]:p.lineTo(*v)
    p.close();c.drawPath(p,paint(rgb,a))
def coords(cx,cy,v): return cx+v[0],cy+v[1]

# Four radial slots and four concave locking arcs, 45 degrees offset.
def wheel_path():
    p=pathcircle(0,0,WHEEL_R)
    for angle in [45,135,225,315]:
        x,y=pt(D,angle)
        p=skia.Op(p,pathcircle(x,y,LOCK_R+1.8),skia.PathOp.kDifference_PathOp)
    for angle in [0,90,180,270]:
        slot=skia.Path()
        slot.addRoundRect(skia.Rect.MakeLTRB(D-R-PIN_R-3,-PIN_R-1.4,WHEEL_R+20,PIN_R+1.4),PIN_R+1.4,PIN_R+1.4)
        mat=skia.Matrix.RotateDeg(angle)
        slot.transform(mat)
        p=skia.Op(p,slot,skia.PathOp.kDifference_PathOp)
    return p
WHEEL = wheel_path()

def sector(radius, start, sweep):
    path=skia.Path();path.moveTo(0,0);path.lineTo(*pt(radius,start))
    path.arcTo(skia.Rect.MakeLTRB(-radius,-radius,radius,radius),start,sweep,False)
    path.close()
    return path
# The gap is centered on the approaching crank pin to clear the follower
# during pin engagement. Backplate is in a different axial plane.
LOCK = sector(LOCK_R, 91, 178)
def phase(t):
    # Angle measured clockwise from line of centres, start near engagement.
    theta = -65 + t*360/CYCLE
    k=math.floor((theta+45)/360)
    local=theta-k*360
    if -45 <= local <= 45:
        a=math.radians(local)
        pin_x=R*math.cos(a)-D; pin_y=R*math.sin(a)
        direction=math.degrees(math.atan2(pin_y,pin_x))
        if direction>0:direction-=360
        out=-90*k+(direction+135)
        engaged=True
    else:
        out=-90*(k+1) if local>45 else -90*k
        engaged=False
    return theta,out,engaged

def shaft(c,x,y,r,light=False):
    circle(c,x+1.5,y+3,r+3,(13,21,25),.35)
    p=pathcircle(x,y,r)
    gradient_path(c,p,[(x-r,y-r),(x+r,y+r)],[(236,235,217),(104,119,116),(211,222,207)])
    ring(c,x,y,r,(41,53,53),.70,1.3)
    ring(c,x,y,r-4,(253,247,224),.6,1)
    circle(c,x,y,r*.39,(52,62,64))
    # inset slot, shown as a machined shaft head
    line(c,(x-r*.24,y-r*.12),(x+r*.24,y+r*.12),(190,203,187),.86,2)

def mechanism(c,t,small=0):
    theta,out,engaged=phase(t)
    cx,cy=0,0
    # jig / bearing underplate
    c.save()
    p=skia.Rect.MakeXYWH(-235,-245,805,490)
    c.drawRoundRect(p,32,32,paint((113,121,106),.10))
    for px in (-203,538):
        for py in (-214,214):
            ring(c,px,py,7,MUTED,.42,1.1);line(c,(px-3.5,py),(px+3.5,py),MUTED,.5,1)
    c.restore()
    # rotate continuously; subtle engraved backplate tick marks show motion.
    c.save();c.rotate(theta)
    circle(c,1,8,R+14,(24,34,37),.17)
    disc=pathcircle(0,0,R+6)
    gradient_path(c,disc,[(-R,-R),(R,R)],[(102,122,119),(50,71,74),(111,136,133)])
    ring(c,0,0,R+6,INK,.9,2)
    ring(c,0,0,R-8,WHITE,.27,1.2)
    for i in range(48):
        line(c,pt(R-21,i*7.5),pt(R-10,i*7.5),WHITE,.30 if i%4 else .72,2 if i%4==0 else 1)
    # drive pin arm in dark steel, visible over backplate
    c.drawRoundRect(skia.Rect.MakeLTRB(-34,-34,R+14,34),34,34,paint((28,46,51)))
    c.drawRoundRect(skia.Rect.MakeLTRB(-28,-30,R+10,30),30,30,paint((80,107,107)))
    line(c,(-7,-25),(R-2,-25),WHITE,.32,2)
    c.drawPath(LOCK,paint((18,34,42),.94))
    gradient_path(c,LOCK,[(-LOCK_R,-LOCK_R),(LOCK_R,LOCK_R)],[(116,146,140),(63,87,90),(100,123,122)])
    c.drawPath(LOCK,paint(INK,.85,2))
    arc(c,0,0,LOCK_R-6,97,166,WHITE,.40,2)
    shaft(c,0,0,34)
    c.restore()
    # Driven wheel rotates only while the crank pin enters a radial slot.
    c.save();c.translate(D,0);c.rotate(45+out)
    c.save();c.translate(1.5,8);c.drawPath(WHEEL,paint((13,24,27),.30));c.restore()
    c.drawPath(WHEEL,paint((43,56,60)))
    gradient_path(c,WHEEL,[(-WHEEL_R,-WHEEL_R),(WHEEL_R,WHEEL_R)],[(226,231,211),(134,164,166),(209,223,206)])
    c.drawPath(WHEEL,paint((39,67,75),.95,2.4))
    # machining rings/hairlines clipped to the part
    c.save();c.clipPath(WHEEL)
    for r in [73,78,85,111,116,191,202,212]:
        ring(c,0,0,r,(39,79,90),.18 if r in [78,116,202] else .10,1)
    for a in [45,135,225,315]:
        x,y=pt(105,a)
        ring(c,x,y,24,(68,100,100),.34,1);shaft(c,x,y,11)
    c.restore()
    for i in range(4):
        a=45+i*90
        px,py=pt(142,a)
        c.save();c.translate(px,py);c.rotate(a+90)
        # number on each sector follows the wheel. Keep inboard of slots,
        # printed over radial slot's side, not in the opening.
        text(c,["I","II","III","IV"][i],0,5,17,(35,67,72),MONO,1,"center")
        c.restore()
    shaft(c,0,0,36)
    c.restore()
    # The crank pin always remains on the exact orbit and enters a slot
    # with the follower angle set by its instantaneous position.
    px,py=pt(R,theta)
    circle(c,px+1.5,py+4,PIN_R+2,INK,.30)
    circle(c,px,py,PIN_R+1,ORANGE)
    circle(c,px,py,PIN_R-2,GOLD)
    arc(c,px,py,PIN_R-3,210,110,WHITE,.8,1.8)
    circle(c,px,py,4.2,(119,36,17))
    # brief optical marking indicates contact. No geometry is animated by
    # easing other than camera layout/labels.
    if engaged:
        ring(c,px,py,20,ORANGE,.65,1.5)
    return theta,out,engaged

def arrow(c,x,y,r,angle,rgb):
    x1,y1=coords(x,y,pt(r,angle))
    # tangent to circle
    a=angle+90
    poly(c,[(x1,y1),coords(x1,y1,pt(11,a+148)),coords(x1,y1,pt(11,a-148))],rgb)

def chart(c,t,u):
    """Time graph uses same motion law; dwell flat, movement smooth."""
    c.save()
    x0,y0,w,h=859,498,343,198
    # chart is an extension of the mechanical diagram, not a separate card
    line(c,(x0,y0),(x0+w,y0),MUTED,.8,1.3)
    line(c,(x0,y0),(x0,y0-h),MUTED,.8,1.3)
    for j in (0,1,2,3,4):
        yy=y0-j*h/4
        line(c,(x0,yy),(x0+w,yy),MUTED,.21,1)
    text(c,"INPUT / 0–720°",x0,y0-h-24,16,BLUE,MONO,u)
    text(c,"OUTPUT / 0–180°",x0,y0-h-1,16,ORANGE,MONO,u)
    # two revolutions, exact input and output plotting. Normalize to 720deg.
    sec=(t-6.15)*1.8
    dur=7.44
    start=0.0
    p1=skia.Path();p2=skia.Path()
    first=True
    for i in range(241):
        frac=i/240
        tt=start+dur*frac
        _,out,_=phase(tt)
        inp=frac
        val=-out/180
        xx=x0+frac*w;yy1=y0-inp*h;yy2=y0-clamp(val)*h
        if first:p1.moveTo(xx,yy1);p2.moveTo(xx,yy2);first=False
        else:p1.lineTo(xx,yy1);p2.lineTo(xx,yy2)
    c.save();c.clipRect(skia.Rect.MakeLTRB(x0-2,y0-h-6,x0+w*mh.smoothstep(t,6.18,7.24)+5,y0+6))
    c.drawPath(p1,paint(BLUE,.82*u,3))
    c.drawPath(p2,paint(ORANGE,1*u,4))
    c.restore()
    prog=clamp((t-6.15)/5.25)
    if prog>0.2:
        q=mh.smoothstep(t,7.4,8.15)
        text(c,"2 driver turns",x0+w,y0+21,13,MUTED,MONO,q,"right")
        text(c,"90°",x0,y0+95,76,ORANGE,FACE,q)
        text(c,"per full turn",x0+155,y0+87,24,INK,REG,q)
        text(c,"WITH A PAUSE BETWEEN STEPS",x0,y0+120,14,MUTED,MONO,q)
    c.restore()

def frame(t):
    s=skia.Surface(W,H);c=s.getCanvas()
    bg=skia.GradientShader.MakeLinear([(0,0),(W,H)],[col((251,244,225)),col(PAPER),col((219,220,202))])
    c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=bg))
    # faint engineering blueprint rulers, subtle paper texture in final conversion.
    for x in range(58,1220,32):line(c,(x,130),(x,615),MUTED,.047,1)
    for y in range(130,616,32):line(c,(58,y),(1220,y),MUTED,.047,1)
    text(c,"MOTION STUDY / 02",55,35,14,MUTED,MONO)
    text(c,"MECHANICAL ENGINEERING",1224,35,14,MUTED,MONO,1,"right")
    line(c,(55,52),(1225,52),MUTED,.48,1)
    a=mh.smoothstep(t,5.8,6.5)
    # Real motion dominates from the first frame. Shift the view into a
    # final explanatory mechanical / displacement comparison.
    scale=mh.lerp(.94,.79,a)
    c.save();c.translate(mh.lerp(475,318,a),mh.lerp(367,370,a));c.scale(scale,scale)
    theta,rot,engaged=mechanism(c,t)
    arc(c,0,0,R+29,-130,100,BLUE,.72,2.2)
    arrow(c,0,0,R+29,-30,BLUE)
    if engaged:
        arc(c,D,0,WHEEL_R+22,218,-80,ORANGE,.78,2.5)
    c.restore()
    # One title, a changing real-time observation rather than disconnected cards.
    if t<2.4:
        text(c,"A spin becomes a step.",55,111,55,INK,FACE)
    elif t<5.8:
        text(c,"The Geneva drive.",55,111,55,INK,FACE)
        text(c,"FOUR SLOTS / ONE CRANK PIN",1224,100,15,MUTED,MONO,1,"right")
    else:
        text(c,"One turn. One step.",55,111,55,INK,FACE)
        text(c,"A 4-SLOT EXTERNAL GENEVA",1224,100,15,MUTED,MONO,1,"right")
    # Label input and output based on actual positions
    in_x=mh.lerp(475,318,a);out_x=in_x+D*scale
    txt_y=mh.lerp(639,585,a)
    text(c,"INPUT",in_x,txt_y,17,BLUE,MONO,1,"center")
    text(c,"Spins continuously",in_x,txt_y+24,22,INK,REG,1,"center")
    text(c,"OUTPUT",out_x,txt_y,17,ORANGE,MONO,1,"center")
    text(c,"Moves in steps",out_x,txt_y+24,22,INK,REG,1,"center")
    # live phase indicator based on exact computed engagement.
    status = "PIN ENGAGED" if engaged else "WHEEL AT REST"
    rgb=ORANGE if engaged else BLUE
    circle(c,65,681,5,rgb)
    text(c,("PIN ENGAGED / INDEXING" if engaged else "DWELL / WHEEL LOCKED"),79,686,17,rgb,MONO)
    text(c,"ILLUSTRATIVE MODEL / NOT TO SCALE",1224,686,14,MUTED,MONO,1,"right")
    if a>.02:
        c.save();c.clipRect(skia.Rect.MakeLTRB(840,134,1250,652));chart(c,t,a);c.restore()
    return mh.apply_grain(mh.surface_to_rgb(s),GRAIN)

def soundtrack():
    n=round(DURATION*ae.SR)
    mix=np.zeros((n,2),np.float64)
    # Original mechanical sound bed: softly pulsing tuned pads and precise
    # crank entry/exit foley, no sampled music.
    for start,dur,freqs in [(0,4.8,(98,146.83,196,293.66)),(3.7,4.5,(110,164.81,220,329.63)),(7.6,3.8,(123.47,185,246.94,369.99))]:
        mix=ae.mix_stereo(mix,ae.synth_chord_pad(dur,freqs,.30),start)
    # constant motor pulse timed to the crank cycle
    mix=ae.mix_stereo(mix,ae.synth_percussion_pulse(DURATION,60/(CYCLE/8),.21),0)
    for k in range(4):
        entry=(20/360)*CYCLE+k*CYCLE;exit=entry+CYCLE/4
        if entry<DURATION:
            mix=ae.mix_stereo(mix,ae.synth_mechanical_click(40+k,.36),entry,-.35)
            mix=ae.mix_stereo(mix,ae.synth_riser(.42,128,376,.12),entry+.05,.1)
        if exit<DURATION:
            mix=ae.mix_stereo(mix,ae.synth_mechanical_click(71+k,.38),exit,.35)
            mix=ae.mix_stereo(mix,ae.synth_impact(.45,.34,20+k),exit,.25)
    mix=ae.mix_stereo(mix,ae.synth_riser(.6,110,440,.14),5.7)
    mix*=np.minimum(1,np.arange(n)/(ae.SR*.025))[:,None]*np.minimum(1,(n-np.arange(n))/(ae.SR*.30))[:,None]
    raw=OUT/"sound-raw.wav";wav=OUT/"sound.wav"
    sf.write(raw,mix/max(1,np.max(np.abs(mix))),ae.SR,subtype="PCM_24")
    ae.master_to_lufs(raw,wav,-15.5)
    return wav

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--stills",action="store_true")
    args=parser.parse_args()
    if args.stills:
        from PIL import Image
        for t in [.05,.64,1.4,4.2,6.6,8.4,10.5]:
            Image.fromarray(frame(t)).save(OUT/f"frame-{t:04.2f}.jpg",quality=91)
        return
    wav=soundtrack();dest=OUT/"Geneva-Drive-One-Turn-One-Step.mp4"
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(wav),"-c:v","libx264","-preset","fast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-af","volume=-1.1dB","-movflags","+faststart","-shortest",str(dest)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(round(DURATION*FPS)):proc.stdin.write(frame(i/FPS).tobytes())
    finally:proc.stdin.close()
    if proc.wait():raise SystemExit("Encode failed")
    print(dest)
if __name__=="__main__":main()
