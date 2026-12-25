"""Original illustrated depth comparison. Vertical measurements are proportional.
Source: NOAA Ocean Service, https://oceanservice.noaa.gov/facts/oceandepth.html
Everest elevation & comparison: https://oceanexplorer.noaa.gov/exploration-extras/22-national-ocean-month/
Trench and Everest silhouettes are schematic, not surveyed terrain.
"""
from pathlib import Path
import math, sys, subprocess, argparse
import numpy as np
import skia
import soundfile as sf
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from asq_motion_studio import motion_helpers as mh, audio_engine as ae
OUT=Path(__file__).parent/'output'; OUT.mkdir(exist_ok=True)
W,H,FPS,DUR=1280,720,30,10.5
SCALE=.044
EVEREST=8849; DEEP=10935
mono,_=mh.load_typeface('ASQ_FONT_MONO',('consola.ttf','arial.ttf'))
reg,_=mh.load_typeface('ASQ_FONT_REG',('arial.ttf','segoeui.ttf'))
bold,_=mh.load_typeface('ASQ_FONT_BOLD',('arialbd.ttf','segoeuib.ttf'))
serif,_=mh.load_typeface('ASQ_FONT_SERIF',('georgia.ttf','times.ttf'))
grain=mh.make_paper_grain(H,W,2.0,18)
cream=(247,238,211); dark=(16,43,50); coral=(243,151,91); mint=(155,224,206)
def clamp(a):return max(0,min(1,a))
def color(rgb,a=1):return skia.Color(*rgb,round(255*clamp(a)))
def paint(rgb,a=1,w=None):
 p=skia.Paint(Color=color(rgb,a),AntiAlias=True)
 if w is not None:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
 return p
def path(pts,close=True):
 p=skia.Path();p.moveTo(*pts[0])
 for pt in pts[1:]:p.lineTo(*pt)
 if close:p.close()
 return p
def polygon(c,pts,rgb,a=1,w=None):c.drawPath(path(pts),paint(rgb,a,w))
def line(c,a,b,rgb,a1=1,w=1):c.drawLine(*a,*b,paint(rgb,a1,w))
def text(c,s,x,y,size,rgb=cream,a=1,font=reg):
 c.drawString(s,x,y,skia.Font(font,size),paint(rgb,a))
def textR(c,s,x,y,size,rgb=cream,a=1,font=reg):
 f=skia.Font(font,size);c.drawString(s,x-f.measureText(s),y,f,paint(rgb,a))
def rect(c,x,y,w,h,rgb,a=1):c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),paint(rgb,a))
def grad(c,r,pts,cs):
 sh=skia.GradientShader.MakeLinear(pts,[color(z) for z in cs]);c.drawRect(r,skia.Paint(Shader=sh))
def ease(t,a,b):return mh.smoothstep(t,a,b)
def lerp(a,b,t):return mh.lerp(a,b,t)
# Shape uses a fixed vertical scale. The silhouette's width is schematic.
MOUNTAIN=[(-215,0),(-178,-42),(-151,-31),(-131,-102),(-108,-82),(-76,-162),(-49,-149),(-21,-246),(0,-EVEREST*SCALE),(22,-348),(40,-268),(69,-247),(86,-186),(118,-160),(145,-76),(187,-58),(215,0)]
def mountain(c,x,base,t,sub):
 c.save();c.translate(x,base)
 m=path(MOUNTAIN);c.drawPath(m,paint((196,199,178)))
 c.save();c.clipPath(m,True)
 # broad planes cut from the silhouette, with fine angular ridges.
 polygon(c,[(-230,10),(0,-389),(-34,-205),(-129,-55)],(125,145,138))
 polygon(c,[(0,-389),(48,-272),(88,-185),(62,-84),(27,15),(-34,-205)],(225,221,194))
 polygon(c,[(0,-389),(92,-181),(215,0),(62,-84),(20,-204)],(98,126,126))
 polygon(c,[(-21,-246),(0,-389),(22,-348),(40,-268),(14,-280),(-5,-213),(-15,-253),(-26,-210)],(250,247,227))
 polygon(c,[(0,-389),(22,-348),(40,-268),(69,-247),(86,-186),(44,-225),(27,-208),(21,-265),(12,-248),(-4,-287)],(203,224,213))
 # ink hachures along facets, different ridge directions
 for i in range(25):
  u=i/25; yy=-320+u*320; xx=-9-150*u
  line(c,(xx,yy),(xx+45,yy+22),(31,69,73),.13,1)
  xx=19+134*u;line(c,(xx,yy),(xx+55,yy+35),(18,62,67),.20,1)
 for i in range(14):
  yy=-170+i*12;line(c,(-80+i*.8,yy),(32+i*2,yy+28),(252,242,209),.10,1)
 if sub>0:
  rect(c,-230,-410,460,425,(16,113,132),.34*sub)
 c.restore();c.drawPath(m,paint((237,241,216),.64,1.4));c.restore()
def trench(c,y,t,alpha):
 # documented depth drives the floor, widths/shape are illustrative
 floor=y+DEEP*SCALE
 pts=[(485,y+20),(540,y+35),(578,y+149),(612,y+214),(616,y+322),(628,floor-54),(640,floor-14),(643,floor),(1077,floor),(1090,floor-24),(1100,floor-119),(1136,y+257),(1167,y+111),(1198,y+55),(1280,y+23),(1280,800),(485,800)]
 p=path(pts); c.drawPath(p,paint((7,26,32),alpha))
 c.save();c.clipPath(p,True)
 for i in range(18):
  dy=i*12; contour=[(480,y+30+dy),(555,y+65+dy),(591,y+178+dy),(608,y+266+dy),(630,floor-38+dy),(643,floor+17+dy),(1077,floor+17+dy),(1097,floor-98+dy),(1135,y+268+dy),(1155,y+125+dy),(1282,y+44+dy)]
  c.drawPath(path(contour,False),paint((70,151,144),.22*alpha,1.3))
 c.restore()
 c.drawPath(path(pts[:-2],False),paint((112,174,157),.48*alpha,1.6))
def submersible(c,x,y,phase,a):
 # tiny, diagrammatic research sub with moving propeller/light beam, not to scale
 c.save();c.translate(x,y)
 polygon(c,[(11,-3),(85,-23),(85,18),(11,4)],(222,239,172),.12*a)
 c.drawOval(skia.Rect.MakeXYWH(-21,-9,40,18),paint((227,180,96),a))
 c.drawCircle(7,-1,5,paint((17,57,61),a))
 rect(c,-9,8,22,3,(202,217,185),a)
 line(c,(-23,-9*math.cos(phase)),(-23,9*math.cos(phase)),cream,a,1.5)
 c.restore()
def frame(t):
 s=skia.Surface(W,H);c=s.getCanvas()
 # Beginning: mountain above sea, camera then follows the sea to a full-depth section.
 move=ease(t,2.4,5.5)
 surface=lerp(557,121,move)
 shift=ease(t,3.35,7.20)
 base=surface+DEEP*SCALE*shift
 bg=skia.GradientShader.MakeLinear([(0,0),(0,H)],[color((239,232,209)),color((192,211,197)),color((190,213,203))])
 c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=bg))
 # thin atlas-style clouds; slow relative movement beyond the mountain
 for i in range(4):
  x=(490+i*199+10*t)%900+350
  yy=65+31*i
  line(c,(x,yy),(x+80,yy),(255,247,222),.35,3)
 # ocean water, large textured layer, surface remains visible at every instant.
 grad(c,skia.Rect.MakeXYWH(0,surface,W,H-surface),[(0,surface),(0,surface+510)],[(55,132,143),(15,68,84),(3,24,38)])
 for k in range(26):
  p=(k*40+9*t)%(H+80)+surface
  if p<H:line(c,(490,p),(1250,p),(136,205,193),.045,1)
 # subtle directional surface caustics. No disconnected glowing abstract shapes.
 for k in range(18):
  x=(k*89+16*t)%W
  polygon(c,[(x,surface+2),(x+17,surface+2),(x+103,surface+124),(x+38,surface+109)],(193,230,210),.065)
 trench(c,surface,t,move)
 # fine ocean particles drift in different laminar currents
 for j in range(58):
  xx=496+(j*113+11*t*(1+j%3*.32))%775
  yy=surface+13+(j*j*53+4*t)%490
  if yy<656:c.drawCircle(xx,yy,.5+(j%3)*.25,paint(mint,.13*move))
 mountain(c,860,base,t,shift)
 # near-surface waves move across the whole frame
 for j in range(3):
  pts=[(x,surface+j*3+math.sin(x*.038+t*3+j)*1.2) for x in range(0,W+5,8)]
  c.drawPath(path(pts,False),paint((222,248,219),.7 if j==0 else .25,1.1))
 # vertical ruler in right margin; clip to chart area only.
 for dd in range(500,11001,500):
  y=surface+dd*SCALE
  if y>H-65:continue
  major=dd%2000==0
  line(c,(1192 if major else 1205,y),(1218,y),cream,.65 if major else .34,1.3)
  if major:textR(c,f'{dd//1000} km',1182,y+5,14,cream,.74,mono)
 if move>.03:
  y=surface+lerp(100,DEEP-500,ease(t,2.7,6.9))*SCALE
  submersible(c,1080-32*move,y,t*19,move*(1-ease(t,7.1,7.7)))
 # editorial hierarchy: first hook, then comparison, then one understandable payoff.
 start=1-ease(t,2.2,3.05)
 text(c,'ATLAS / 01',57,68,17,dark,1,mono)
 text(c,'The highest',55,179,63,dark,start,serif);text(c,'place on Earth.',55,247,63,dark,start,serif)
 text(c,'8,849 m',59,339,68,dark,start,bold)
 text(c,'Mount Everest, above sea level.',61,378,23,dark,start)
 # Below water, readable typography follows submerging camera with simple fades.
 second=ease(t,4.70,5.25)*(1-ease(t,6.8,7.4))
 text(c,'Now put it',57,255,61,cream,second,serif)
 text(c,'underwater.',57,323,61,cream,second,serif)
 text(c,'Challenger Deep',60,411,27,mint,second,bold)
 text(c,'10,935 m below sea level',60,447,23,cream,second)
 final=ease(t,7.35,8.02)
 # The key number derives directly from the two measured heights.
 text(c,'2.1 km',54,306,100,cream,final,bold)
 text(c,'of water would still remain',61,368,28,cream,final)
 text(c,'above Everest’s summit.',61,403,28,cream,final)
 text(c,'10,935 m  −  8,849 m  =  2,086 m',61,467,17,mint,final,mono)
 # Bracket for actual remaining depth, end aligned to the summit.
 if final>.01:
  top=surface; y=surface+(DEEP-EVEREST)*SCALE
  line(c,(849,top),(849,y),coral,final,2)
  line(c,(839,top),(859,top),coral,final,2);line(c,(839,y),(859,y),coral,final,2)
  line(c,(859,y),(950,y),coral,final,1.0)
  text(c,'2,086 m',963,y+5,20,coral,final,bold)
  text(c,'CHALLENGER DEEP',747,surface+DEEP*SCALE+33,15,cream,final,mono)
 if t<2.7:
  text(c,'EVEREST',904,base-EVEREST*SCALE+15,15,dark,start,mono)
  line(c,(865,base-EVEREST*SCALE),(894,base-EVEREST*SCALE),dark,start,1)
 # small labels never overlay the core fact.
 text(c,'SEA LEVEL',1111,surface-13,13,dark,1,mono)
 c.drawRect(skia.Rect.MakeXYWH(0,663,W,57),paint((10,35,43)))
 line(c,(56,663),(1224,663),mint,.50)
 text(c,'NOAA / OCEAN EXPLORATION',57,695,13,mint,1,mono)
 textR(c,'VERTICAL SCALE PROPORTIONAL  •  SCHEMATIC TERRAIN',1224,695,13,mint,1,mono)
 return mh.apply_grain(mh.surface_to_rgb(s),grain)
def audio():
 n=round(DUR*ae.SR);mix=np.zeros((n,2));
 # Original tonal bed with restrained depth pulses and sonar pings.
 for a,d,ch in [(0,4.4,(73.42,146.83,220,329.63)),(3.1,5.2,(65.41,130.81,196,293.66)),(7.0,3.5,(82.41,164.81,246.94,329.63))]:
  mix=ae.mix_stereo(mix,ae.synth_chord_pad(d,ch,.30),a)
 for at in [2.42,5.55,7.20]:
  mix=ae.mix_stereo(mix,ae.synth_impact(1,.53,21+round(at)),at)
  mix=ae.mix_stereo(mix,ae.synth_riser(.34,95,310,.20),at-.34)
 for i,at in enumerate([3.5,4.3,5.1,5.9,6.7,7.5]):
  # underwater acoustic tick with echo
  d=.47; tt=np.arange(round(ae.SR*d))/ae.SR
  sig=np.sin(2*math.pi*(690-i*30)*tt)*np.exp(-tt*12)*np.minimum(1,tt*70)*.085
  mix=ae.mix_stereo(mix,np.stack([sig,sig*.74],axis=1),at,-.35+i*.12)
 fade=np.minimum(1,np.arange(n)/(ae.SR*.10))*np.minimum(1,(n-np.arange(n))/(ae.SR*.30))
 mix*=fade[:,None]; raw=OUT/'audio_raw.wav';wav=OUT/'audio.wav';sf.write(raw,mix/max(1,np.max(np.abs(mix))),ae.SR)
 return ae.master_to_lufs(raw,wav,-15)
def main():
 p=argparse.ArgumentParser();p.add_argument('--stills',action='store_true');args=p.parse_args()
 if args.stills:
  from PIL import Image
  for i,t in enumerate([.9,2.8,4.4,6.5,8.4,10.1]):Image.fromarray(frame(t)).save(OUT/f'frame-{i}.jpg',quality=93)
  return
 wav=audio();dest=OUT/'Below-Everest.mp4'
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(dest)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for i in range(round(DUR*FPS)):proc.stdin.write(frame(i/FPS).tobytes())
 finally:proc.stdin.close()
 if proc.wait():raise SystemExit('Encode failed')
 print(dest)
if __name__=='__main__':main()
