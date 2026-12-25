"""Polished editorial cut of the Geneva drive (same analytic kinematics).

Uses the original renderer's geometry, typography and sound. Re-directed
with a moving macro detail, engraved metal edge treatment, and live chart.
"""
import argparse
import subprocess
import math
import skia
from render_demo import *

def trim_blur(rgb, alpha, blur=4):
    p=paint(rgb,alpha);p.setImageFilter(skia.ImageFilters.Blur(blur,blur));return p

def machining(c,t):
    # Underplate shadow, static with the lighting direction.
    c.save();c.translate(2,9)
    c.drawRoundRect(skia.Rect.MakeXYWH(-235,-245,805,490),32,32,trim_blur((18,34,35),.16,12))
    c.restore()
    mechanism(c,t)
    theta, out, engaged=phase(t)
    # Thin specular relief and bevel on the follower face, clipped to the
    # exact same profile so the pin-slot contact remains unaffected.
    c.save();c.translate(D,0);c.rotate(45+out)
    c.save();c.clipPath(WHEEL)
    c.translate(-2,-2)
    c.drawPath(WHEEL,paint(WHITE,.50,3.2))
    c.translate(4,4)
    c.drawPath(WHEEL,paint((30,55,61),.28,4.5))
    c.restore();c.restore()
    # Polished pin face highlight (small, crisp, not a glow).
    px,py=pt(R,theta)
    arc(c,px,py,PIN_R-2,192,130,WHITE,.86,1.8)
    return theta,out,engaged

def live_chart(c,t,alpha):
    x0,y0,w,h=852,480,365,224
    a=alpha
    c.save()
    # Full-cycle chart, input and output normalized separately but angular
    # ranges marked. A translating time cursor is tied to live crank angle.
    for j in range(5):
        yy=y0-j*h/4
        line(c,(x0,yy),(x0+w,yy),MUTED,.20*a,1)
    line(c,(x0,y0),(x0+w,y0),MUTED,.65*a)
    line(c,(x0,y0),(x0,y0-h),MUTED,.65*a)
    text(c,"ONE COMPLETE INPUT REVOLUTION",x0,y0-h-49,13,MUTED,MONO,a)
    line(c,(x0,y0-h-31),(x0+20,y0-h-31),BLUE,a,3)
    text(c,"INPUT 0–360°",x0+31,y0-h-25,16,BLUE,MONO,a)
    line(c,(x0+185,y0-h-31),(x0+205,y0-h-31),ORANGE,a,3)
    text(c,"OUTPUT 0–90°",x0+214,y0-h-25,16,ORANGE,MONO,a)
    basecycle=math.floor(t/CYCLE)
    phase_t=t%CYCLE if t<11.0 else CYCLE
    u=phase_t/CYCLE
    _,val,_=phase(phase_t)
    inp=x0+w*u
    end_y=y0-h*clamp(-val/90)
    # Show the dwell interval with a light paper tint. Both line shapes
    # are generated from the identical analytical motion function.
    x_entry=x0+w*(20/360);x_exit=x_entry+w*.25
    c.drawRect(skia.Rect.MakeLTRB(x_entry,y0-h,x_exit,y0),paint(ORANGE,.065*a))
    path1=skia.Path();path2=skia.Path()
    for i in range(181):
        frac=i/180;x=x0+frac*w;_,q,_=phase(frac*CYCLE)
        y1=y0-h*frac;y2=y0-h*clamp(-q/90)
        if i:path1.lineTo(x,y1);path2.lineTo(x,y2)
        else:path1.moveTo(x,y1);path2.moveTo(x,y2)
    c.drawPath(path1,paint(BLUE,.23*a,2))
    c.drawPath(path2,paint(ORANGE,.23*a,3))
    c.save();c.clipRect(skia.Rect.MakeLTRB(x0-3,y0-h-4,inp+1,y0+4))
    c.drawPath(path1,paint(BLUE,.9*a,3));c.drawPath(path2,paint(ORANGE,a,4))
    c.restore()
    line(c,(inp,y0-h),(inp,y0),INK,.40*a,1)
    circle(c,inp,y0-h*u,5,BLUE,a)
    circle(c,inp,end_y,6,ORANGE,a)
    ring(c,inp,end_y,9,ORANGE,.37*a,1.4)
    text(c,"INDEX",x_entry+4,y0-h+17,12,ORANGE,MONO,a)
    text(c,"DWELL",x_exit+17,y0-h+17,12,MUTED,MONO,a)
    text(c,"0",x0,y0+22,13,MUTED,MONO,a)
    text(c,"360°",x0+w,y0+22,13,MUTED,MONO,a,"right")
    text(c,"90°",x0,y0+101,83,ORANGE,FACE,a)
    text(c,"per revolution",x0+165,y0+93,24,INK,REG,a)
    text(c,"THE REST IS A PAUSE",x0,y0+126,14,MUTED,MONO,a)
    c.restore()

def moving_title(c,s,y,t,start,alpha=1):
    u=mh.expo_out((t-start)/.35)
    c.save();c.clipRect(skia.Rect.MakeLTRB(50,y-64,1235,y+8))
    text(c,s,55,y+32*(1-u),56,INK,FACE,u*alpha)
    c.restore()

def polished_frame(t):
    surface=skia.Surface(W,H);c=surface.getCanvas()
    g=skia.GradientShader.MakeLinear([(0,0),(W,H)],[col((252,246,231)),col(PAPER),col((216,218,203))])
    c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=g))
    for x in range(58,1220,32):line(c,(x,132),(x,612),MUTED,.045,1)
    for y in range(132,616,32):line(c,(58,y),(1220,y),MUTED,.045,1)
    text(c,"ASQ MOTION STUDIO   /   MECHANICAL PRINCIPLES",55,35,13,MUTED,MONO)
    text(c,"02   /   GENEVA DRIVE",1224,35,14,MUTED,MONO,1,"right")
    line(c,(55,52),(1225,52),MUTED,.43,1)
    # On the second engagement, push in to see the same mechanism's
    # exact metal-on-metal contact. Follow the pin along the slot.
    close=mh.smoothstep(t,2.85,3.65)*(1-mh.smoothstep(t,4.92,5.62))
    a=mh.smoothstep(t,5.70,6.50)
    theta,out,engaged=phase(t)
    px,py=pt(R,theta)
    overview_scale=mh.lerp(.94,.79,a)
    zoom=mh.lerp(overview_scale,1.62,close)
    # Focus follows pin only during the actual contact; no geometry is
    # adjusted. The motion camera interpolates smoothly before/after.
    focus_x=mh.lerp(165,px,0.28)
    focus_y=mh.lerp(0,py,0.22)
    overview_x=mh.lerp(475,318,a)
    overview_y=mh.lerp(367,367,a)
    ox=mh.lerp(overview_x,640-focus_x*zoom,close)
    oy=mh.lerp(overview_y,364-focus_y*zoom,close)
    c.save();c.clipRect(skia.Rect.MakeLTRB(55,130,mh.lerp(1225,810,a),612))
    c.translate(ox,oy);c.scale(zoom,zoom)
    machining(c,t)
    arc(c,0,0,R+19,-130,100,BLUE,.72*(1-close),2.2)
    arrow(c,0,0,R+19,-30,BLUE)
    if engaged and close<.5: arc(c,D,0,WHEEL_R+22,218,-80,ORANGE,.78,2.5)
    c.restore()
    # Dynamic editorial chapter emphasis and single purpose-built callout.
    if t<2.85:
        moving_title(c,"A spin becomes a step.",111,t,0)
        text(c,"CONTINUOUS INPUT   /   INTERMITTENT OUTPUT",1224,101,13,MUTED,MONO,1,"right")
    elif t<5.7:
        moving_title(c,"The pin drives the slot.",111,t,2.85)
        text(c,"DETAIL   /   CRANK PIN ENGAGEMENT",1224,101,13,MUTED,MONO,1,"right")
    else:
        moving_title(c,"One turn. One step.",111,t,5.7)
        text(c,"POSITION VS TIME",1224,101,14,MUTED,MONO,1,"right")
    # Macro annotation anchored to actual crank pin rather than frozen label.
    if close>.25 and engaged:
        sx,sy=ox+px*zoom,oy+py*zoom
        u=mh.smoothstep(close,.25,.78)
        tx,ty=1010,570
        line(c,(sx+17,sy+13),(tx-18,ty-27),ORANGE,.83*u,1.5)
        circle(c,sx+17,sy+13,3,ORANGE,u)
        c.drawRoundRect(skia.Rect.MakeLTRB(tx-10,ty-47,1218,ty+13),7,7,paint((251,245,230),.88*u))
        text(c,"CRANK PIN",tx,ty-19,15,ORANGE,MONO,u)
        text(c,"Engages the slot",tx,ty+3,21,INK,REG,u)
    # Fade overview labels out for close-up, then give them their own
    # space below the mechanism and plot.
    label_alpha=1-mh.smoothstep(close,.06,.34)
    label_y=mh.lerp(640,591,a)
    text(c,"INPUT",overview_x,label_y,17,BLUE,MONO,label_alpha,"center")
    text(c,"Spins continuously",overview_x,label_y+24,22,INK,REG,label_alpha,"center")
    text(c,"OUTPUT",overview_x+D*overview_scale,label_y,17,ORANGE,MONO,label_alpha,"center")
    text(c,"Moves in steps",overview_x+D*overview_scale,label_y+24,22,INK,REG,label_alpha,"center")
    if close>0:
        text(c,"The driving pin enters a radial slot, then releases it.",640,646,26,INK,REG,mh.smoothstep(close,.52,.90),"center")
    rgb=ORANGE if engaged else BLUE
    circle(c,65,681,5,rgb)
    text(c,("INDEX / PIN ENGAGED" if engaged else "DWELL / WHEEL LOCKED"),79,686,17,rgb,MONO)
    text(c,"ILLUSTRATIVE MODEL / NOT TO SCALE",1224,686,13,MUTED,MONO,1,"right")
    if a>.01: live_chart(c,t,a)
    return mh.apply_grain(mh.surface_to_rgb(surface),GRAIN)

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--stills",action="store_true");args=parser.parse_args()
    if args.stills:
        from PIL import Image
        for t in [.6,3.7,4.3,5.4,7.9,10.9]:
            Image.fromarray(polished_frame(t)).save(OUT/f"polished-{t:04.2f}.jpg",quality=92)
        return
    # Generate the original mechanical foley from the reusable source.
    wav=soundtrack()
    dest=OUT/"Geneva-Drive-Polished.mp4"
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(wav),"-c:v","libx264","-preset","fast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-af","volume=-1.1dB","-movflags","+faststart","-shortest",str(dest)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(round(DURATION*FPS)):p.stdin.write(polished_frame(i/FPS).tobytes())
    finally:p.stdin.close()
    if p.wait(): raise SystemExit("Encode failed")
    print(dest)
if __name__=="__main__":main()
