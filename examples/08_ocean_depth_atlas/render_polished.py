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
# A deterministic layered relief illustration with jagged rocky ridgeline.
# The exact summit and sea-level base remain vertically proportional.
MOUNTAIN=[(-215,0),(-192,-37),(-175,-29),(-155,-83),(-136,-66),(-121,-120),(-98,-107),(-79,-170),(-61,-156),(-48,-210),(-35,-200),(-23,-260),(-12,-282),(0,-EVEREST*SCALE),(15,-358),(28,-349),(36,-294),(50,-282),(70,-237),(87,-220),(111,-176),(130,-157),(147,-104),(167,-90),(191,-47),(215,0)]
# Sculpted planes. Each contains smaller etched ridges and grain.
def build_mountain():
 from PIL import Image,ImageDraw
 mW,mH=444,400; surf=skia.Surface(mW,mH);cc=surf.getCanvas();cc.clear(skia.ColorTRANSPARENT)
 cc.translate(mW/2,mH-3)
 m=path(MOUNTAIN);cc.drawPath(m,paint((138,155,150)))
 cc.save();cc.clipPath(m,True)
 planes=[
 ([(-215,0),(-150,-80),(-74,-171),(0,-389),(-31,-220),(-54,-133),(-94,-66)],(108,130,126)),
 ([(0,-389),(-31,-220),(-54,-133),(-94,-66),(-113,0),(34,0),(17,-115),(12,-235)],(213,214,192)),
 ([(0,-389),(18,-359),(50,-282),(87,-220),(61,-153),(12,-235)],(151,174,168)),
 ([(12,-235),(61,-153),(68,-70),(34,0),(17,-115)],(119,147,143)),
 ([(61,-153),(87,-220),(130,-157),(147,-104),(215,0),(68,-70)],(76,106,109)),
 ([(-48,-210),(-79,-170),(-98,-107),(-70,-77),(-54,-133)],(183,198,181)),
 ([(-150,-80),(-175,-29),(-192,-37),(-215,0),(-113,0),(-94,-66)],(161,166,143)),
 ([(0,-389),(-11,-289),(-23,-260),(-29,-236),(-15,-247),(-3,-225),(10,-273),(13,-247),(21,-261),(34,-294),(28,-349),(15,-358)],(246,245,224)),
 ([(0,-389),(18,-359),(28,-349),(36,-294),(50,-282),(69,-240),(48,-255),(34,-237),(26,-267),(17,-261),(12,-303)],(205,226,217)),
 ([(-79,-170),(-54,-133),(-48,-164),(-35,-176),(-42,-188)],(218,223,199)),
 ([(61,-153),(85,-169),(113,-137),(94,-126),(77,-127)],(183,199,183)),
 ]
 for pts,col in planes:polygon(cc,pts,col)
 rng=np.random.default_rng(81)
 # Ridges run downward from the summit and branches; texture follows the slope.
 for i in range(170):
  yy=float(rng.uniform(-370,-8));u=(yy+389)/389
  xx=float(rng.uniform(-205*u,205*u))
  dx=(xx/170)*float(rng.uniform(10,38));dy=float(rng.uniform(8,30))
  line(cc,(xx,yy),(xx+dx,yy+dy),(25,62,64),float(rng.uniform(.055,.20)),float(rng.uniform(.45,1.4)))
  if i%3==0:line(cc,(xx+1,yy),(xx+dx+1,yy+dy),(248,249,221),.18,.6)
 # Snow streaks extend down from ridges with an irregular edge.
 for xx,yy,dx,dy in [(-12,-280,-64,115),(8,-281,22,113),(35,-270,34,85),(-37,-190,-46,67),(78,-170,33,63)]:
  polygon(cc,[(xx,yy),(xx+dx*.32,yy+dy*.46),(xx+dx,yy+dy),(xx+dx*.52-7,yy+dy*.43)],(237,244,224),.43)
 # fine deterministic paper mottling on the visible mountain only.
 for i in range(1800):
  xx=float(rng.uniform(-219,219));yy=float(rng.uniform(-389,0))
  cc.drawCircle(xx,yy,float(rng.uniform(.2,1)),paint((23,47,49) if i%3 else (246,246,226),.12))
 cc.restore();cc.drawPath(m,paint((239,244,222),.74,1))
 return surf.makeImageSnapshot()
MOUNTAIN_ART=build_mountain()
def mountain(c,x,base,t,surface):
 # Cold atmospheric wash only over portions actually submerged.
 c.save();c.translate(x,base)
 c.drawImage(MOUNTAIN_ART,-222,-397)
 if base>surface:
  c.save();c.clipPath(path(MOUNTAIN),True)
  c.clipRect(skia.Rect.MakeXYWH(-225,surface-base,450,800))
  rect(c,-225,-400,450,415,(13,106,129),.38)
  c.restore()
 c.restore()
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
 shift=ease(t,2.95,7.20)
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
 for k in range(12):
  x=(k*111+10*t)%W
  pts=[(x,surface+2),(x+9,surface+2),(x+65,surface+174),(x+36,surface+142)]
  polygon(c,pts,(193,230,210),.045*(.6+.4*math.sin(t*.8+k)))
 trench(c,surface,t,move)
 # fine ocean particles drift in different laminar currents
 for j in range(58):
  xx=496+(j*113+11*t*(1+j%3*.32))%775
  yy=surface+13+(j*j*53+4*t)%490
  if yy<656:c.drawCircle(xx,yy,.5+(j%3)*.25,paint(mint,.13*move))
 mountain(c,860,base,t,surface)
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
 text(c,'EARTH  /  DEPTH IN PERSPECTIVE',57,68,16,dark,1,mono)
 text(c,'Could Everest fit',55,179,51,dark,start,serif);text(c,'in the ocean?',55,243,59,dark,start,serif)
 text(c,'8,849 m',59,339,68,dark,start,bold)
 text(c,'Mount Everest, above sea level.',61,378,23,dark,start)
 # Below water, readable typography follows submerging camera with simple fades.
 second=ease(t,4.65,5.25)*(1-ease(t,6.8,7.4))
 text(c,'Now put it',57,274,60,cream,second,serif)
 text(c,'underwater.',57,340,60,cream,second,serif)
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
  line(c,(849,top),(849,lerp(top,y,final)),coral,final,2)
  line(c,(839,top),(859,top),coral,final,2);line(c,(839,y),(859,y),coral,final,2)
  line(c,(859,y),(950,y),coral,final,1.0)
  text(c,'2,086 m',963,y+5,20,coral,final,bold)
  text(c,'CHALLENGER DEEP',747,surface+DEEP*SCALE+33,15,cream,final,mono)
 if t<2.7:
  text(c,'EVEREST',904,base-EVEREST*SCALE+15,15,dark,start,mono)
  line(c,(865,base-EVEREST*SCALE),(894,base-EVEREST*SCALE),dark,start,1)
  xx=1090; top=base-EVEREST*SCALE; low=base
  line(c,(xx,top),(xx,low),dark,.52*start,1.2)
  line(c,(xx-7,top),(xx+7,top),dark,.65*start,1.4)
  line(c,(xx-7,low),(xx+7,low),dark,.65*start,1.4)
  text(c,'8.85 km',xx+12,(top+low)/2+5,15,dark,start,mono)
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
 mix*=fade[:,None]; raw=OUT/'polished-audio-raw.wav';wav=OUT/'polished-audio.wav';sf.write(raw,mix/max(1,np.max(np.abs(mix))),ae.SR)
 return ae.master_to_lufs(raw,wav,-15)
def main():
 p=argparse.ArgumentParser();p.add_argument('--stills',action='store_true');args=p.parse_args()
 if args.stills:
  from PIL import Image
  for i,t in enumerate([.9,2.8,4.4,6.5,8.4,10.1]):Image.fromarray(frame(t)).save(OUT/f'polished-{i}.jpg',quality=93)
  return
 wav=audio();dest=OUT/'Below-Everest-Polished.mp4'
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(dest)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for i in range(round(DUR*FPS)):proc.stdin.write(frame(i/FPS).tobytes())
 finally:proc.stdin.close()
 if proc.wait():raise SystemExit('Encode failed')
 print(dest)
if __name__=='__main__':main()
