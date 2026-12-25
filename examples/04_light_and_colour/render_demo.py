"""A short, original stylized optics explainer; educational illustration, not an exact optical simulation."""
import math, os, sys, subprocess, argparse
from pathlib import Path
import numpy as np
import skia
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from asq_motion_studio import motion_helpers as mh
from asq_motion_studio import audio_engine as ae
import soundfile as sf
P=Path(__file__).parent
OUT=P/'output'; OUT.mkdir(exist_ok=True)
W,H,FPS,DUR=1280,720,30,8.4
tf,_=mh.load_typeface('ASQ_FONT_BOLD',('arialbd.ttf','segoeuib.ttf'))
reg,_=mh.load_typeface('ASQ_FONT_REG',('arial.ttf','segoeui.ttf'))
mono,_=mh.load_typeface('ASQ_FONT_MONO',('consola.ttf','arial.ttf'))
colors=[(252,77,77),(255,135,58),(255,217,88),(111,235,155),(77,191,255),(112,112,255),(190,110,248)]
ink=(14,18,27); paper=(245,242,224); blue=(116,190,255)
grain=mh.make_paper_grain(H,W,2,42)
def cl(a):return max(0,min(1,a))
def col(rgb,a=1):return skia.Color(*rgb,round(255*cl(a)))
def paint(rgb,a=1,stroke=None,blur=0):
 p=skia.Paint(Color=col(rgb,a),AntiAlias=True)
 if stroke is not None:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(stroke);p.setStrokeCap(skia.Paint.kRound_Cap)
 if blur:p.setImageFilter(skia.ImageFilters.Blur(blur,blur))
 return p
def line(c,a,b,rgb=paper,alpha=1,w=1,blur=0):c.drawLine(*a,*b,paint(rgb,alpha,w,blur))
def shape(c,points,rgb,alpha=1,stroke=None):
 path=skia.Path();path.moveTo(*points[0]);[path.lineTo(*v) for v in points[1:]];path.close()
 c.drawPath(path,paint(rgb,alpha,stroke))
 return path
def txt(c,s,x,y,size,rgb=paper,alpha=1,face=tf,center=False):
 f=skia.Font(face,size);x=x-f.measureText(s)/2 if center else x;c.drawString(s,x,y,f,paint(rgb,alpha))
def clip_txt(c,s,x,y,size,t,rgb=paper,face=tf):
 a=mh.expo_out(t/.47); c.save();c.clipRect(skia.Rect.MakeXYWH(x,y-size,1200,size*1.28*a));txt(c,s,x,y+18*(1-a),size,rgb,1,face);c.restore()
def beam(c,a,b,rgb,w=3,alpha=1):
 for sz,alp,blur in [(w*22,.075,20),(w*9,.19,8),(w*3,.32,3),(w,1,0)]:
  line(c,a,b,rgb,alpha*alp,sz,blur)
def background(c,t):
 g=skia.GradientShader.MakeRadial((750+80*math.sin(t*.6),335+30*math.cos(t*.5)),800,[col((24,37,55)),col(ink),col((6,9,17))])
 c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=g))
 c.save()
 for i in range(21):
  x=(i*64-15*t)%1344-30;line(c,(x,76),(x,650),(104,149,183),.055,1)
 for j in range(10):
  y=80+j*64;line(c,(31,y),(1240,y),(104,149,183),.055,1)
 c.restore()
 # sparse slow floating points, not a random confetti layer
 for j in range(16):
  x=(j*193+23*t)%W;y=(j*j*37+7*t)%H
  c.drawCircle(x,y,1.2,paint((157,188,218),.22))
def diagram(c,t):
 # Stylized prism cross-section: beam refracts at both faces, red deflects less than violet.
 p=mh.smoothstep(t,1.05,2.30)
 cx=760-45*p; cy=318
 ap=(cx,cy-180); left=(cx-212,cy+166); right=(cx+212,cy+166)
 entry=(cx-120,cy+14); exit=(cx+139,cy+45)
 # prism material; faceted shape and optical highlight with subtle floating silhouette
 sh=skia.GradientShader.MakeLinear([ap,right],[col((105,164,204),.28),col((55,76,107),.13),col((117,162,184),.30)])
 path=skia.Path();path.moveTo(*ap);path.lineTo(*left);path.lineTo(*right);path.close()
 c.drawPath(path,skia.Paint(Shader=sh,AntiAlias=True))
 c.drawPath(path,paint((183,216,232),.78,2))
 shape(c,[ap,(cx+42,cy+145),left],(117,184,232),.075)
 line(c,ap,(cx+42,cy+145),(182,219,234),.28,1.1)
 line(c,(cx-184,cy+145),(cx+190,cy+145),(180,205,231),.30,1)
 # incident beam approaches from beyond edge, cross-section highlight moves with its arrival
 travel=mh.smoothstep(t,.2,1.0)
 xend=mh.lerp(-30,entry[0],travel)
 beam(c,(-20,entry[1]),(xend,entry[1]),(236,245,255),4.3,1)
 inner=mh.smoothstep(t,1.0,1.42)
 end=(mh.lerp(entry[0],exit[0],inner),mh.lerp(entry[1],exit[1],inner))
 beam(c,entry,end,(240,246,255),4,inner)
 # fan out individual bands gradually, then keep upper hand clear for type
 mix=mh.smoothstep(t,1.40,2.82)
 for i,rgb in enumerate(colors):
  # illustrative spectral deviation, not a calibrated ray tracer
  theta=math.radians(4+8*i);length=620*mix
  yo=(i-3)*4*mix
  beg=(exit[0],exit[1]+yo)
  endp=(beg[0]+math.cos(theta)*length,beg[1]+math.sin(theta)*length)
  # Continuous rainbow field between representative wavelengths.
  if i<len(colors)-1 and mix>.01:
   theta2=math.radians(4+8*(i+1)); beg2=(exit[0],exit[1]+(i-2)*4*mix)
   end2=(beg2[0]+math.cos(theta2)*length,beg2[1]+math.sin(theta2)*length)
   shape(c,[beg,endp,end2,beg2],rgb,.15*mix)
  beam(c,beg,endp,rgb,3.4, mix)
  if mix>.4:
   dx=min(1130,endp[0]);dy=beg[1]+math.tan(theta)*(dx-beg[0])
   c.drawCircle(dx,dy,3,paint(rgb,.84*mix))
 # dashed construction axis behind trace
 for x in range(40,1250,26):line(c,(x,entry[1]-35),(x+9,entry[1]-35),(141,176,198),.18,1)
 if t>2.3:
  alpha=mh.smoothstep(t,2.3,2.75)
  txt(c,"WHITE LIGHT",88,entry[1]-52,15,(186,210,233),alpha,mono)
  txt(c,"PRISM",cx-22,cy+203,15,(186,210,233),alpha,mono,True)
  txt(c,"RED",1154,385,16,colors[0],alpha,mono)
  txt(c,"VIOLET",1000,597,16,colors[-1],alpha,mono)
def spectrum(c,t):
 # Newton-style adjacent inverse prisms: a stylized demonstration of
 # recombination. The second prism is inverted, with the two facing surfaces
 # parallel. Close spacing limits spectral displacement.
 u=mh.smoothstep(t,5.06,5.70); q=mh.smoothstep(t,5.85,6.65)
 cy=376; left_c=365; R=156; half=126
 a=(left_c,cy-145); b=(left_c-R,cy+half); c1=(left_c+R,cy+half)
 # draw actual prism triangular silhouettes using matching face gradients
 def glass(points,alpha=1):
  path=skia.Path();path.moveTo(*points[0]);[path.lineTo(*v) for v in points[1:]];path.close()
  g=skia.GradientShader.MakeLinear([points[0],points[2]],[col((100,170,225),.32*alpha),col((36,73,126),.14*alpha),col((140,200,226),.22*alpha)])
  c.drawPath(path,skia.Paint(Shader=g,AntiAlias=True))
  c.drawPath(path,paint((196,230,246),.85*alpha,2))
  mid=((points[1][0]+points[2][0])/2,(points[1][1]+points[2][1])/2)
  line(c,points[0],mid,(181,221,244),.27*alpha,1)
 return_dummy=None
 glass([a,b,c1])
 # second prism slides into place with its left face parallel to prism 1 right face
 second_x=mh.lerp(1170,715,q)
 second_a=(second_x-R,cy-145);second_b=(second_x+R,cy-145);second_c=(second_x,cy+half)
 glass([second_c,second_a,second_b],u)
 # entry and exit positions are computed directly on sloped prism surfaces.
 y_in=cy-8
 entry_x=left_c-R*((y_in-(cy-145))/(half+145))
 x_exit=left_c+R*((cy+12-(cy-145))/(half+145))
 beam(c,(-25,y_in),(entry_x,y_in),(238,249,255),4,1)
 beam(c,(entry_x,y_in),(x_exit,cy+12),(239,248,255),3.5,1)
 # spread rays from the first sloping face to their corresponding entry on
 # the inverse prism. Each band travels to a different point inside it and
 # rejoins the illuminated beam as the prisms approach.
 for i,rgb in enumerate(colors):
  by=cy+12+(i-3)*4.2
  bx=left_c+R*((by-(cy-145))/(half+145))
  ey=cy+23+i*13.5+(1-q)*i*13
  ex=second_x-R+R*((ey-(cy-145))/(half+145))
  beam(c,(bx,by),(ex,ey),rgb,3.2,u)
  # light through second glass. The inverse refraction brings bands together.
  ry=cy+55+(i-3)*2.1
  rx=second_x+R-R*((ry-(cy-145))/(half+145))
  beam(c,(ex,ey),(rx,ry),rgb,2.7,q)
 # white beam appears after inverse prism intercepts the spectrum.
 ry=cy+55;rx=second_x+R-R*((ry-(cy-145))/(half+145))
 out=mh.smoothstep(t,6.48,7.17)
 beam(c,(rx,ry),(mh.lerp(rx,1310,out),ry),(245,253,255),4.8,out)
 # calibrated highlights make the light travel, not just sit as a slide.
 for k in range(4):
  v=(t*1.1+k*.25)%1
  x=mh.lerp(rx,1310,v)
  if out>0.8:c.drawCircle(x,ry,2.5,paint((255,255,255),.48*out))
 fade=mh.smoothstep(t,6.66,7.18)
 txt(c,"DISPERSE",left_c,552,17,(184,214,235),u,mono,True)
 txt(c,"RECOMBINE",second_x,552,17,(184,214,235),q,mono,True)
 txt(c,"WHITE LIGHT",1030,ry-28,16,paper,fade,mono)
 txt(c,"The colours were there all along.",71,617,31,paper,fade,reg)
def frame(t):
 surface=skia.Surface(W,H);c=surface.getCanvas();background(c,t)
 if t<5.1:
  c.save();c.clipRect(skia.Rect.MakeWH(W,650));diagram(c,t);c.restore()
 else:spectrum(c,t)
 # typography is integrated with the beam layout and changes with the narrative.
 if t<2.25:
  clip_txt(c,"WHITE LIGHT",67,123,74,t-.06,paper)
  txt(c,"Looks like one colour.",73,181,30,(182,210,232),mh.smoothstep(t,.35,1.1),reg)
 elif t<5.1:
  clip_txt(c,"IT'S A",67,118,66,t-2.28)
  clip_txt(c,"SPECTRUM.",66,191,93,t-2.33,(238,245,235))
  txt(c,"Different wavelengths bend",70,562,28,paper,mh.smoothstep(t,2.75,3.13),reg)
  txt(c,"by different amounts.",70,604,28,paper,mh.smoothstep(t,2.75,3.13),reg)
 else:
  clip_txt(c,"CAN WE REVERSE IT?",69,143,70,t-5.10,paper)
  txt(c,"A second, inverted prism can recombine the spectrum.",74,200,28,(189,221,236),mh.smoothstep(t,5.56,6.14),reg)
 line(c,(68,662),(1210,662),(120,159,187),.35,1)
 txt(c,"OPTICS  /  EDUCATIONAL ILLUSTRATION",70,689,15,(165,192,214),1,mono)
 txt(c,"NOT TO SCALE",1111,689,15,(165,192,214),1,mono)
 return mh.apply_grain(mh.surface_to_rgb(surface),grain)
def soundtrack():
 n=int(DUR*ae.SR); mix=np.zeros((n,2),dtype=np.float64)
 mix=ae.mix_stereo(mix,ae.synth_chord_pad(2.8,(110,165,220,277),.30),0)
 mix=ae.mix_stereo(mix,ae.synth_chord_pad(3.8,(130.81,196,261.63,329.63),.30),2.15)
 mix=ae.mix_stereo(mix,ae.synth_chord_pad(3.4,(146.83,220,293.66,440),.31),5.0)
 mix=ae.mix_stereo(mix,ae.synth_riser(.65,130,840,.24),.65)
 mix=ae.mix_stereo(mix,ae.synth_impact(.65,.48,3),1.35)
 for i in range(7):
  mix=ae.mix_stereo(mix,ae.synth_mechanical_click(12+i,.23),1.47+i*.17,-.55+i*.18)
 mix=ae.mix_stereo(mix,ae.synth_impact(.8,.64,11),5.1)
 mix=ae.mix_stereo(mix,ae.synth_riser(.40,220,880,.22),4.7)
 fade=np.minimum(1,np.arange(n)/(ae.SR*.035))*np.minimum(1,(n-np.arange(n))/(ae.SR*.25))
 mix*=fade[:,None]
 raw=OUT/'sound-raw.wav';wav=OUT/'sound.wav';sf.write(raw,mix/max(1,np.max(np.abs(mix))),ae.SR,subtype='PCM_24')
 subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-af','loudnorm=I=-15:TP=-2.5:LRA=8','-ar','48000','-ac','2',str(wav)],check=True)
 return wav
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--stills',action='store_true');parser.add_argument('--ending-only',action='store_true');args=parser.parse_args()
 if args.stills:
  from PIL import Image
  for i,t in enumerate([.8,1.7,2.8,4.5,5.4,6.9]): Image.fromarray(frame(t)).save(OUT/f'frame-{i}.jpg',quality=90)
  return
 wav=soundtrack();dest=OUT/('Recombine-ending.mp4' if args.ending_only else 'Light-Revealed-v2.mp4')
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(dest)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for i in range(round(5.1*FPS) if args.ending_only else 0,round(DUR*FPS)):proc.stdin.write(frame(i/FPS).tobytes())
 finally:proc.stdin.close()
 if proc.wait():raise SystemExit('Encode failed')
 print(dest)
if __name__=='__main__':main()
