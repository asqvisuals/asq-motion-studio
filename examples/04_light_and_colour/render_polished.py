"""Original optics illustration: dispersion and recombination in one continuous composition.
References: Institute of Physics, Working with two prisms. Schematic, not ray-traced.
Uses repository Skia drawing, motion easing, paper grain and original audio engine.
"""
from pathlib import Path
import math,sys,subprocess,argparse
import numpy as np
import skia
import soundfile as sf
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'src'))
from asq_motion_studio import motion_helpers as mh,audio_engine as ae
P=Path(__file__).parent;OUT=P/'output';OUT.mkdir(exist_ok=True)
W,H,FPS,DUR=1280,720,30,10.0
B,_=mh.load_typeface('ASQ_FONT_BOLD',('arialbd.ttf','segoeuib.ttf'))
R,_=mh.load_typeface('ASQ_FONT_REG',('arial.ttf','segoeui.ttf'))
M,_=mh.load_typeface('ASQ_FONT_MONO',('consola.ttf','arial.ttf'))
G=mh.make_paper_grain(H,W,1.6,42)
WHITE=(239,247,248); MUTED=(143,169,182); GOLD=(217,185,124)
COLORS=[(253,71,63),(255,145,58),(250,225,93),(103,232,151),(49,201,251),(105,119,255),(197,104,247)]
def cl(x):return min(1,max(0,x))
def color(rgb,a=1):return skia.Color(*rgb,int(255*cl(a)))
def paint(rgb,a=1,w=None):
 p=skia.Paint(Color=color(rgb,a),AntiAlias=True)
 if w is not None:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
 return p
def poly(c,points,rgb,a=1,w=None):
 p=skia.Path();p.moveTo(*points[0])
 for pt in points[1:]:p.lineTo(*pt)
 p.close();c.drawPath(p,paint(rgb,a,w));return p
def line(c,a,b,rgb=WHITE,opacity=1,w=1):
 c.drawLine(*a,*b,paint(rgb,opacity,w))
def txt(c,s,x,y,n,rgb=WHITE,a=1,font=R):
 c.drawString(s,x,y,skia.Font(font,n),paint(rgb,a))
def center(c,s,x,y,n,rgb=WHITE,a=1,font=R):
 f=skia.Font(font,n);txt(c,s,x-f.measureText(s)/2,y,n,rgb,a,font)
def eased(t,start,end):return mh.smoothstep(t,start,end)
def lerp(a,b,t):return mh.lerp(a,b,t)
def xy(a,b,t):return (lerp(a[0],b[0],t),lerp(a[1],b[1],t))
def beam(c,a,b,rgb,w=3,opacity=1):
 if opacity<=.001:return
 # Layered soft halo with efficient wide outlines and a sharp optical core.
 for k,al in [(18,.024),(11,.044),(6,.09),(3,.15),(1,1)]:
  line(c,a,b,rgb,opacity*al,w*k)
def glass(c,points,a=1):
 if a<.001:return
 # a shallow oblique extrusion, with faceted sides and a polished transparent face
 p0,p1,p2=points; d=(32,-20)
 back=[(x+d[0],y+d[1]) for x,y in points]
 poly(c,back,(89,142,171),.12*a)
 poly(c,[p0,p1,back[1],back[0]],(144,209,229),.23*a)
 poly(c,[p0,p2,back[2],back[0]],(71,120,150),.35*a)
 poly(c,[p1,p2,back[2],back[1]],(45,76,94),.31*a)
 face=poly(c,points,(84,135,170),.14*a)
 c.save();c.clipPath(face,True)
 g=skia.GradientShader.MakeLinear([p0,p2],[color((188,228,244),.32*a), color((45,81,107),.06*a),color((130,201,227),.19*a)])
 c.drawPath(face,skia.Paint(Shader=g,AntiAlias=True))
 # narrow angled reflection ribbons; contained inside the optical glass
 for j in range(3):
  k=.18+j*.055;u=xy(p0,p1,k);v=xy(p2,p1,k)
  z=xy(p0,p1,k+.018);w=xy(p2,p1,k+.018)
  poly(c,[u,v,w,z],(215,241,250),(.07-.014*j)*a)
 c.restore()
 poly(c,points,(198,230,241),.78*a,1.8);poly(c,back,(118,178,200),.34*a,1.2)
 for j in range(3):line(c,points[j],back[j],(203,239,250),.82*a,1.1)
 # nearer edge highlights
 line(c,p0,p1,(232,250,251),.92*a,1.3)
 line(c,p1,p2,(165,214,229),.45*a,1.3)
def background(c,t):
 grad=skia.GradientShader.MakeRadial((690+55*math.sin(t*.37),335),870,[color((30,51,67)),color((13,26,38)),color((5,12,19))])
 c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=grad))
 # subtle engraved optical bench marks, not a decorative full-screen grid
 for x in range(76,1210,34):line(c,(x,574),(x,580 if x%170 else 586),(115,157,174),.18,1)
 line(c,(65,574),(1215,574),(115,157,174),.18,1)
 line(c,(64,72),(1216,72),(118,165,182),.30,1)
 txt(c,'OPTICS  /  SPECTRAL DISPERSION',65,52,15,MUTED,1,M)
 txt(c,'ASQ MOTION STUDIES',975,52,15,MUTED,1,M)
def heading(c,kicker,headline,desc,alpha):
 txt(c,kicker,68,105,13,GOLD,alpha,M)
 txt(c,headline,66,167,53,WHITE,alpha,B)
 txt(c,desc,69,200,22,MUTED,alpha,R)
def frame(t):
 s=skia.Surface(W,H);c=s.getCanvas();background(c,t)
 # first prism smoothly slides left and scales down, creating room for the second.
 m=eased(t,4.55,6.05); q=eased(t,5.20,7.10)
 h=lerp(164,142,m); r=lerp(205,154,m);cy=386;cx=lerp(706,345,m)
 ap=(cx,cy-h);bl=(cx-r,cy+h*.87);br=(cx+r,cy+h*.87)
 x2=lerp(1390,805,q); cy2=cy
 tp=(x2,cy2+h*.87);tl=(x2-r,cy2-h);tr=(x2+r,cy2-h)
 c.save();c.clipRect(skia.Rect.MakeXYWH(0,200,W,373))
 glass(c,[ap,bl,br])
 if q>.001:glass(c,[tp,tl,tr])
 # calculate exact intersections on the two illustrated face edges.
 yin=cy-22; yout=cy+10
 p1=xy(ap,bl,(yin-ap[1])/(bl[1]-ap[1]))
 p2=xy(ap,br,(yout-ap[1])/(br[1]-ap[1]))
 incoming=eased(t,.12,.92); inside=eased(t,.79,1.38)
 beam(c,(-30,yin),xy((-30,yin),p1,incoming),WHITE,3.8)
 beam(c,p1,xy(p1,p2,inside),WHITE,3.1,inside)
 fan=eased(t,1.13,2.75); join=eased(t,6.75,7.55)
 # The continuous rainbow first emerges to screen right; when the inverted
 # prism arrives, rays terminate on its left face and converge inside.
 for i,rgb in enumerate(COLORS):
  ang=math.radians(3+6.6*i); start=(p2[0],p2[1]+(i-3)*2.4*fan)
  ext=(start[0]+(1310-start[0])*fan,start[1]+(1310-start[0])*math.tan(ang)*fan)
  ey=cy+20+i*16
  ex=xy(tl,tp,(ey-tl[1])/(tp[1]-tl[1]))
  # second prism intercepts the fan only once it is in the viewing field
  aim=eased(t,5.20,5.80)
  stop=xy(ext,ex,aim)
  if i<6 and fan>.02:
   ang2=math.radians(3+6.6*(i+1))
   s2=(p2[0],p2[1]+(i-2)*2.4*fan)
   e2=(s2[0]+(1310-s2[0])*fan,s2[1]+(1310-s2[0])*math.tan(ang2)*fan)
   ey2=cy+20+(i+1)*16
   ex2=xy(tl,tp,(ey2-tl[1])/(tp[1]-tl[1]))
   poly(c,[start,stop,xy(e2,ex2,aim),s2],rgb,.14*fan)
  beam(c,start,stop,rgb,2.5,fan)
  if q>.01:
   yy=cy+64+(i-3)*1.6
   exit2=xy(tr,tp,(yy-tr[1])/(tp[1]-tr[1]))
   beam(c,ex,xy(ex,exit2,join),rgb,2.3,q*join)
 yy=cy+64; exit2=xy(tr,tp,(yy-tr[1])/(tp[1]-tr[1]))
 out=eased(t,7.38,8.0)
 beam(c,exit2,xy(exit2,(1308,yy),out),WHITE,4.2,out)
 c.restore()
 # white specular glints at incident / exit surfaces
 for pp,op in [(p1,incoming),(p2,inside),(exit2,out)]:
  if op>.02:
   c.drawCircle(*pp,4.4,paint(WHITE,.55*op));c.drawCircle(*pp,1.9,paint(WHITE,op))
 a1=1-eased(t,2.05,2.38)
 a2=eased(t,2.22,2.60)*(1-eased(t,4.52,4.91))
 a3=eased(t,4.88,5.28)*(1-eased(t,8.02,8.4))
 a4=eased(t,8.22,8.63)
 heading(c,'INCIDENT LIGHT','White light.','It looks like a single colour.',a1)
 heading(c,'DISPERSION','Every colour was already there.','A prism bends different wavelengths by different amounts.',a2)
 heading(c,'RECOMBINATION','Reverse the experiment.','An inverted prism brings the spectrum together.',a3)
 heading(c,'RESULT','Back to white.','The colours were never created; they were separated.',a4)
 label=eased(t,1.4,2.0)
 txt(c,'WHITE LIGHT',66,yin-18,15,WHITE,label,M)
 center(c,'PRISM 01',cx,550,15,MUTED,label,M)
 if q>.1:center(c,'PRISM 02  /  INVERTED',x2,550,15,MUTED,q,M)
 if fan>.7 and q<.3:
  txt(c,'RED',1153, yout+14,14,COLORS[0],1-q,M)
  txt(c,'VIOLET',1020,548,14,COLORS[-1],1-q,M)
 if out>.6:txt(c,'WHITE LIGHT',1036,yy-21,15,WHITE,out,M)
 # animate a small horizontal visible-spectrum ruler, then collapse it at recombination
 ruler=eased(t,2.45,3.0)*(1-eased(t,4.45,4.9))
 if ruler>.01:
  xx=70
  for i,rgb in enumerate(COLORS):
   c.drawRect(skia.Rect.MakeXYWH(xx+i*46,608,45*ruler,7),paint(rgb,ruler))
  txt(c,'LONGER WAVELENGTH',70,635,11,MUTED,ruler,M)
  txt(c,'SHORTER',306,635,11,MUTED,ruler,M)
 if a4>.01:
  txt(c,'DISPERSE',65,627,15,GOLD,a4,M);line(c,(159,622),(212,622),GOLD,a4,1.3);txt(c,'RECOMBINE',228,627,15,GOLD,a4,M)
 line(c,(65,658),(1215,658),MUTED,.3)
 txt(c,'EDUCATIONAL ILLUSTRATION  /  NOT TO SCALE',65,687,13,MUTED,1,M)
 txt(c,'VISIBLE LIGHT',1093,687,13,MUTED,1,M)
 return mh.apply_grain(mh.surface_to_rgb(s),G)
def sound():
 n=round(DUR*ae.SR);mix=np.zeros((n,2))
 for at,d,ch in [(0,4.5,(110,165,220,277)),(3.3,4.5,(130.81,196,261.63,329.63)),(7.1,2.9,(146.83,220,293.66,440))]:
  mix=ae.mix_stereo(mix,ae.synth_chord_pad(d,ch,.30),at)
 for at in [1.38,5.55,7.50]:
  mix=ae.mix_stereo(mix,ae.synth_impact(.65,.48,round(at*10)),at)
  mix=ae.mix_stereo(mix,ae.synth_riser(.37,130,670,.18),at-.37)
 for i in range(7):mix=ae.mix_stereo(mix,ae.synth_mechanical_click(12+i,.18),1.45+i*.17,-.5+i*.16)
 fade=np.minimum(1,np.arange(n)/(ae.SR*.04))*np.minimum(1,(n-np.arange(n))/(ae.SR*.3))
 mix*=fade[:,None];raw=OUT/'polish-raw.wav';wav=OUT/'polish.wav';sf.write(raw,mix/max(1,np.max(np.abs(mix))),ae.SR)
 return ae.master_to_lufs(raw,wav,-15)
def main():
 p=argparse.ArgumentParser();p.add_argument('--stills',action='store_true');args=p.parse_args()
 if args.stills:
  from PIL import Image
  for i,t in enumerate([.6,1.7,3.3,5.35,6.4,8.8]):Image.fromarray(frame(t)).save(OUT/f'polished-{i}.jpg',quality=92)
  return
 wav=sound();dest=OUT/'Light-Recombined-Polished.mp4'
 proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(dest)],stdin=subprocess.PIPE)
 try:
  for i in range(round(DUR*FPS)):proc.stdin.write(frame(i/FPS).tobytes())
 finally:proc.stdin.close()
 if proc.wait():raise SystemExit('Encode failed')
 print(dest)
if __name__=='__main__':main()
