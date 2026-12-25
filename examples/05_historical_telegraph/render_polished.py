"""A tactile, original interpretation of the 24 May 1844 Washington–Baltimore telegram.
All geometry and sounds are generated locally. Map, key and code marks are stylized,
not a reconstruction of the precise machine, route or American Morse alphabet.
"""
from pathlib import Path
import argparse, math, sys, subprocess
import numpy as np
import skia
import soundfile as sf
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from asq_motion_studio import motion_helpers as mh
from asq_motion_studio import audio_engine as ae
OUT = Path(__file__).parent / 'output'
W,H,FPS,DUR = 1280,720,30,10.8
ink=(18,37,35); forest=(27,49,45); dark=(11,28,26)
ivory=(244,231,198); gold=(196,158,92); cream=(247,236,212)
red=(178,67,43); muted=(120,143,122); shade=(73,58,34)
grain=mh.make_paper_grain(H,W,3,1844)
serif,_=mh.load_typeface('ASQ_FONT_SERIF',('georgia.ttf','times.ttf'))
sans,_=mh.load_typeface('ASQ_FONT_REG',('segoeui.ttf','arial.ttf'))
mono,_=mh.load_typeface('ASQ_FONT_MONO',('consola.ttf','cour.ttf'))
bold,_=mh.load_typeface('ASQ_FONT_BOLD',('georgiab.ttf','timesbd.ttf'))
def clamp(x):return min(1,max(0,x))
def co(rgb,a=1):return skia.Color(*rgb,round(255*clamp(a)))
def P(rgb,a=1,stroke=0,blur=0):
 p=skia.Paint(Color=co(rgb,a),AntiAlias=True)
 if stroke:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(stroke);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
 if blur:p.setImageFilter(skia.ImageFilters.Blur(blur,blur))
 return p
def rect(c,x,y,w,h,rgb,a=1,r=0,stroke=0):
 p=P(rgb,a,stroke)
 if r:c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r,p)
 else:c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),p)
def ellipse(c,x,y,w,h,rgb,a=1,stroke=0):
 c.drawOval(skia.Rect.MakeXYWH(x,y,w,h),P(rgb,a,stroke))
def path(c,pts,rgb,a=1,stroke=0,close=False):
 q=skia.Path();q.moveTo(*pts[0]);[q.lineTo(*p) for p in pts[1:]]
 if close:q.close()
 c.drawPath(q,P(rgb,a,stroke))
 return q
def line(c,x1,y1,x2,y2,rgb=gold,a=1,w=1):c.drawLine(x1,y1,x2,y2,P(rgb,a,w))
def text(c,s,x,y,size,rgb=cream,face=sans,a=1,align='left'):
 f=skia.Font(face,size);sw=f.measureText(s)
 c.drawString(s,x-(sw/2 if align=='center' else sw if align=='right' else 0),y,f,P(rgb,a))
def tracked(c,s,x,y,size,rgb=gold,spacing=3,a=1):
 f=skia.Font(mono,size)
 for ch in s:
  c.drawString(ch,x,y,f,P(rgb,a));x+=f.measureText(ch)+spacing
def grad(c,x,y,w,h,colors,stops=None,rad=0,vertical=True):
 g=skia.GradientShader.MakeLinear([(x,y),(x if vertical else x+w,y+h if vertical else y)],[co(z) for z in colors],stops)
 p=skia.Paint(Shader=g,AntiAlias=True)
 if rad:c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),rad,rad,p)
 else:c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),p)
def reveal(c,s,x,y,size,t,start,rgb=cream,face=serif,span=.48):
 v=mh.expo_out((t-start)/span);f=skia.Font(face,size)
 c.save();c.clipRect(skia.Rect.MakeXYWH(x-2,y-size-3,(f.measureText(s)+5)*v,size*1.4))
 text(c,s,x,y+12*(1-v),size,rgb,face,v);c.restore()
def background(c,t,light=False):
 if light:
  g=skia.GradientShader.MakeRadial((750,310),900,[co((252,242,219)),co((223,211,176)),co((194,181,144))])
 else:
  g=skia.GradientShader.MakeRadial((900,300),970,[co((45,70,58)),co(forest),co(dark)])
 c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=g))
 # fine print registration border and rhythmic etched-line texture
 cc=(103,117,91) if light else (150,163,123)
 for i in range(-H, W, 15):
  line(c,i+t*4,0,i+H+t*4,H,cc,.052,.8)
 rect(c,20,20,W-40,H-40,cc,.38,0,1)
 for x in [20,1260]:
  for y in [20,700]:
   line(c,x-8,y,x+8,y,cc,.8,.8);line(c,x,y-8,x,y+8,cc,.8,.8)
def screw(c,x,y,r=10):
 ellipse(c,x-r-1,y-r+3,2*r+2,2*r+2,(27,32,23),.72)
 ellipse(c,x-r,y-r,2*r,2*r,(116,82,40))
 ellipse(c,x-r+2,y-r+1,2*r-4,2*r-4,(207,167,91))
 line(c,x-r*.59,y+r*.2,x+r*.59,y-r*.2,(70,49,20),.9,2)
 ellipse(c,x-r+3,y-r+2,2*r-6,2*r-6,(254,214,146),.65,.6)
PULSES=[(.20,.11),(.48,.11),(.81,.25),(1.25,.12),(1.49,.27),(1.97,.12),(2.22,.11),(2.46,.25),(2.90,.12)]
def pressing(t):
 v=0
 for s,d in PULSES:
  v=max(v,mh.smoothstep(t,s,s+.045)*(1-mh.smoothstep(t,s+d,s+d+.065)))
 return v
def wire(c,pts,rgb=gold,w=3,a=1):
 path(c,pts,(7,18,15),a,w+4);path(c,pts,(139,92,44),a,w+1);path(c,pts,rgb,a,w*.53)
def coil(c,x,y,w,h):
 # wound solenoid with readable circular brass ends, stacked copper loops
 rect(c,x,y,w,h,(40,36,23),1,7)
 for j in range(17):
  xx=x+8+j*(w-16)/16
  line(c,xx,y+4,xx,y+h-4,(156,87,43),1,3.4)
  line(c,xx-1,y+6,xx-1,y+h*.55,(245,176,95),.78,1.2)
 ellipse(c,x-7,y-4,19,h+8,(129,93,48))
 ellipse(c,x+w-9,y-4,19,h+8,(213,174,96))
def machine(c,t):
 p=pressing(t)
 # telegraph silhouette sits on beveled walnut wood base, with dimensional brass hardware.
 c.save();c.translate(588,249);c.scale(1.12,1.12)
 # broad shadow under wood
 c.drawOval(skia.Rect.MakeXYWH(-10,230,568,90),P((4,13,10),.55,0,22))
 c.drawOval(skia.Rect.MakeXYWH(34,228,487,42),P((4,13,10),.58,0,9))
 path(c,[(2,171),(391,171),(515,230),(123,230)],(100,58,32),1,close=True)
 path(c,[(2,171),(123,230),(123,257),(2,195)],(75,39,24),1,close=True)
 grad(c,123,230,392,28,[(100,55,29),(54,29,21)],rad=3)
 path(c,[(2,171),(391,171),(515,230),(123,230)],(175,116,61),1,close=True)
 path(c,[(11,177),(386,177),(499,227),(128,227)],(136,78,39),1,close=True)
 line(c,4,172,391,172,(220,156,83),.75,1.3)
 line(c,124,230,512,230,(231,163,86),.75,1.2)
 line(c,132,252,504,252,(23,17,12),.55,1.4)
 # engraved grain, clipped to top surface
 c.save();q=path(c,[(11,177),(386,177),(499,227),(128,227)],(142,87,47),1,close=True);c.clipPath(q)
 for i in range(31):
  yy=179+i*1.73;pts=[]
  for j in range(35):
   xx=j*15;pts.append((xx,yy+math.sin(j*.69+i*.57)*1.5))
  path(c,pts,(76,39,21),.24,.75)
  if i%5==1:path(c,[(x,y+.9) for x,y in pts],(222,152,82),.18,.7)
 c.restore()
 # machine posts, brass coil and contacts
 # localized shadows anchor hardware to the polished board.
 c.drawOval(skia.Rect.MakeXYWH(145,184,96,26),P((24,16,10),.52,0,5))
 c.drawOval(skia.Rect.MakeXYWH(323,189,68,18),P((24,16,10),.47,0,4))
 screw(c,140,213,8);screw(c,448,215,8);screw(c,38,183,7)
 grad(c,172,85,45,111,[(84,56,25),(242,196,112),(132,83,37)],None,4,False)
 ellipse(c,158,183,70,22,(119,76,32));ellipse(c,162,181,62,18,(204,162,87))
 grad(c,197,62,22,90,[(96,62,29),(246,204,124),(129,84,37)],None,4,False)
 ellipse(c,191,57,34,14,(238,203,131));screw(c,208,63,7)
 coil(c,64,127,101,39)
 wire(c,[(75,168),(51,179),(30,193),(11,202),(-70,241)],(232,181,101),3)
 wire(c,[(153,163),(174,173),(193,170)],(232,181,101),2)
 # right contact post under key
 grad(c,344,117,28,76,[(101,65,33),(225,178,88),(105,63,26)],None,3,False)
 ellipse(c,339,186,39,13,(138,88,35));ellipse(c,341,183,36,9,(211,174,96))
 grad(c,355,105,16,24,[(95,61,31),(238,202,122),(141,87,31)],None,2,False)
 ellipse(c,351,102,24,9,(240,204,130))
 # lever moves around pivot, black wooden knob on end.
 c.save();c.translate(208,84);c.rotate(-5+8*p)
 grad(c,-124,-13,340,18,[(245,210,128),(178,127,56),(98,66,28)],None,3)
 rect(c,-119,4,333,7,(104,70,29),1,2)
 line(c,-115,-10,210,-10,(255,227,166),.9,1.5)
 # sliding reflected specular highlight follows the direction of contact rotation.
 shine=mh.lerp(-68,98,p)
 line(c,shine,-8,shine+55,-8,(255,239,194),.6,2.2)
 grad(c,169,-74,23,58,[(108,66,29),(213,165,85),(143,84,38)],None,4,False)
 ellipse(c,136,-83,86,30,(17,23,19))
 ellipse(c,140,-94,78,33,(27,34,27))
 ellipse(c,149,-91,60,16,(64,70,47),.85)
 for k in range(8):
  xx=148+8*k
  line(c,xx,-84,xx+2,-78,(119,117,83),.2,.7)
 ellipse(c,145,-88,72,20,(131,124,83),.20,1)
 c.restore()
 screw(c,208,85,9)
 wire(c,[(366,185),(406,190),(442,188),(494,192),(550,185),(655,185)],(239,186,98),3)
 if p>.1:
  c.drawCircle(363,104,6*p,P((255,211,120),.5,0,6))
 c.restore()
 # waveform travels to the right at key press
 for i,(s,d) in enumerate(PULSES):
  q=(t-s)/1.36
  if 0<q<1:
   x=1002+q*305;y=456-5*math.sin(q*math.pi)
   c.drawCircle(x,y,3.7,P((245,213,141),1))
def footer(c,label,t,light=False):
 cc=ink if light else muted
 line(c,52,653,1227,653,cc,.58,1)
 tracked(c,label,54,682,14,cc,1.7)
 tracked(c,"24 MAY 1844",1076,682,15,cc,1)
def scene1(c,t):
 background(c,t)
 tracked(c,"HISTORY OF COMMUNICATION",55,63,15,gold,2.6)
 text(c,"1844",1188,160,137,(116,140,110),serif,.16,'right')
 reveal(c,"A message",52,190,86,t,.03)
 reveal(c,"without a",52,278,86,t,.13)
 reveal(c,"messenger.",52,369,86,t,.26,rgb=(222,182,106))
 text(c,"An electrical pulse carries words",58,436,24,(199,210,176),sans,mh.smoothstep(t,.7,1.15))
 text(c,"along a wire.",58,468,24,(199,210,176),sans,mh.smoothstep(t,.9,1.3))
 machine(c,t)
 # actual key timing rendered as a moving electrical contact trace.
 wave_y=552; start=58; end=495
 line(c,start,wave_y,end,wave_y,(102,141,116),.4,1)
 step=2.5
 pts=[]
 for j in range(176):
  xx=start+j*step;ta=t-(175-j)*.016
  pts.append((xx,wave_y-25*pressing(ta)))
 path(c,pts,(220,181,112),.91,1.8)
 c.drawCircle(end,wave_y-25*pressing(t),3.2,P((245,211,146)))
 tracked(c,"CONTACT SIGNAL",58,584,12,gold,1.2)
 tracked(c,"TELEGRAPH KEY / STYLIZED",740,580,12,gold,1.4,mh.smoothstep(t,1.2,1.5))
 footer(c,"MORSE / WASHINGTON-BALTIMORE DEMONSTRATION",t)
def routepoint(u):
 # intentionally schematic northeast route, not an exact railroad or geographical trace
 a=np.array((538.,490.));b=np.array((634.,451.));d=np.array((745.,285.));z=np.array((1022.,195.))
 return tuple((1-u)**3*a+3*(1-u)**2*u*b+3*(1-u)*u*u*d+u**3*z)
def scene2(c,t):
 background(c,t,True);v=t-3.45
 tracked(c,"AN ELECTRICAL SIGNAL",55,63,15,ink,2.6)
 # subtle longitude/latitude grid, schematic contour and bay relief
 for x in range(460,1220,100):line(c,x,101,x,607,ink,.10,.8)
 for y in range(101,607,84):line(c,458,y,1226,y,ink,.10,.8)
 coast=[(1130,80),(1118,120),(1140,173),(1127,215),(1088,239),(1109,270),(1071,288),(1090,324),(1061,347),(1112,386),(1093,425),(1122,469),(1115,505),(1160,553),(1165,622),(1230,622),(1230,80)]
 q=path(c,coast,(143,167,151),.55,close=True)
 path(c,coast[:-2],(84,121,115),.62,1.8)
 # secondary shoreline hatching
 for i in range(17):
  y=120+i*27;x=1142+13*math.sin(i*1.7)
  line(c,x,y,x+19,y-7,(74,110,101),.25,.7)
 path(c,[(467,523),(480,551),(513,568),(556,570),(579,587),(592,608)],(98,137,128),.65,3)
 path(c,[(474,560),(533,530),(561,531),(603,551),(654,551),(735,518),(811,507),(914,475),(1007,433)],ink,.20,1.2)
 text(c,"MARYLAND",846,435,16,(86,106,84),mono,0.72)
 text(c,"CHESAPEAKE",1136,399,12,(50,93,86),mono,.72)
 text(c,"BAY",1172,417,12,(50,93,86),mono,.72)
 # low-weight parallel guide marks perpendicular to route
 pts=[routepoint(i/100) for i in range(101)]
 path(c,pts,(83,103,89),.35,2.7)
 for i in range(2,100,3):
  x,y=pts[i];x0,y0=pts[i-1];dx=x-x0;dy=y-y0;n=math.hypot(dx,dy);line(c,x-dy/n*5,y+dx/n*5,x+dy/n*5,y-dx/n*5,ink,.36,1.1)
 q=mh.smoothstep(v,.16,2.1)
 if q>0:
  visible=pts[:int(100*q)+1]
  if len(visible)>1:path(c,visible,red,1,4.8)
  x,y=routepoint(q);c.drawCircle(x,y,12,P(red,.18));c.drawCircle(x,y,5,P(red))
 # traveling pulses (convert electrical dots into map movement)
 for i in range(8):
  z=(v-.62-i*.245)/1.31
  if 0<z<1:
   x,y=routepoint(mh.smoothstep(z,0,1));c.drawCircle(x,y,4.7,P(red,.45,0,3));c.drawCircle(x,y,3.1,P((251,232,188)))
 for x,y,caption,sub,labelx,labely in [(538,490,"WASHINGTON, D.C.","U.S. CAPITOL",525,534),(1022,195,"BALTIMORE","MOUNT CLARE DEPOT",1005,151)]:
  z=1 if x<700 else mh.smoothstep(v,1.60,2.05)
  c.drawCircle(x,y,10,P(ink,.88,1.4));c.drawCircle(x,y,5.5,P(red,z))
  text(c,caption,labelx,labely,21,ink,bold,1,'center')
  text(c,sub,labelx,labely+19,12,ink,mono,.82,'center')
 # arrival confirmation: concentric signal rings then a measured typographic stamp.
 for i in range(3):
  r=(v-1.96-i*.28)/.62
  if 0<r<1:c.drawCircle(1022,195,12+34*r,P(red,.55*(1-r),1.7))
 arrive=mh.smoothstep(v,2.14,2.45)
 c.drawCircle(73,505,4.5,P(red,arrive))
 tracked(c,"SIGNAL RECEIVED",89,510,14,red,1.2,arrive)
 line(c,65,523,282*arrive+65*(1-arrive),523,red,.75*arrive,1.5)
 # compass at top right
 c.drawCircle(1190,112,29,P(ink,.45,1))
 path(c,[(1190,89),(1183,113),(1190,107),(1197,113)],ink,.88,close=True)
 text(c,"N",1190,145,13,ink,mono,1,'center')
 reveal(c,"40",54,255,205,v,.10,ink,bold,.62)
 reveal(c,"miles",72,342,84,v,.36,ink,serif)
 line(c,65,367,348,367,red,.76,2)
 text(c,"Washington to Baltimore",66,412,23,ink,sans,mh.smoothstep(v,.6,1))
 text(c,"over a single telegraph line.",66,441,20,ink,sans,mh.smoothstep(v,.8,1.2))
 footer(c,"ROUTE ILLUSTRATION / NOT TO SCALE",t,True)
def scene3(c,t):
 background(c,t);v=t-7.02
 tracked(c,"THE MESSAGE ARRIVES",55,63,15,gold,2.6)
 # scrolling strip unspools from a dark brass roller at far right.
 rollin=mh.smoothstep(v,-.22,1.0)
 x0=mh.lerp(1165,61,rollin); y=212; h=259
 c.drawRect(skia.Rect.MakeXYWH(x0+10,y+15,1250-x0,h),P((0,8,4),.50,0,17))
 c.drawRect(skia.Rect.MakeXYWH(x0+2,y+6,1250-x0,h),P((0,8,4),.33,0,6))
 grad(c,x0,y,1320-x0,h,[(220,199,151),(251,240,213),(246,232,198),(210,184,133)],[0,.14,.84,1])
 # tightly rolled free edge, with narrow highlight and paper fibers from a fixed seed.
 grad(c,x0,y,11,h,[(192,162,110),(255,245,218),(235,216,175)],None,2,False)
 # fine perforations / imaginary paper texture not an accurate code reconstruction
 c.save();c.clipRect(skia.Rect.MakeXYWH(x0,y,1250-x0,h))
 for i in range(77):
  xx=95+(i*137)%1090;yy=y+2+(i*57)%int(h-4)
  line(c,xx,yy,xx+10+(i%8),yy+.9,(118,92,53),.08,.7)
 for i in range(22):
  xx=50+i*53
  line(c,xx,y+12,xx+5,y+14,(98,67,38),.13,.9)
 line(c,x0,y+26,1260,y+26,(143,102,58),.48,1)
 line(c,x0,y+h-27,1260,y+h-27,(143,102,58),.48,1)
 tracked(c,"FROM WASHINGTON  /  TO BALTIMORE",96,y+56,14,ink,1.7)
 tracked(c,"SIGNAL ILLUSTRATION",880,y+56,11,ink,1.25,.7)
 # timed emboss mark impressions appearing ahead of the written translation
 marks=[.22,.48,.7,.9,1.07,1.28,1.45,1.6,1.8,2.01,2.16,2.36,2.5,2.65,2.82,2.97,3.15]
 widths=[13,35,12,33,13,13,34,13,35,13,13,35,13,35,13,13,34]
 xx=96
 for i,s in enumerate(marks):
  z=mh.expo_out((v-s)/.18);ww=widths[i]
  if z>0:
   rect(c,xx,y+78,ww*z,5,(130,100,63),.72,2)
   line(c,xx,y+77,xx+ww*z,y+77,(255,250,228),.8,1.4)
  xx+=ww+14
 quote='"What hath God wrought?"'
 fs=84
 while skia.Font(serif,fs).measureText(quote)>1050:fs-=1
 reveal(c,quote,93,y+182,fs,v,.63,ink,serif,1.24)
 c.restore()
 # paper passes under roller; dimensional brass and dark core.
 grad(c,1187,y-37,71,h+74,[(185,142,70),(236,204,131),(125,84,40),(53,39,24)],None,8,False)
 rect(c,1195,y-35,10,h+71,(239,213,147),.36,3)
 for cy in [y-41,y+h+41]:
  ellipse(c,1179,cy-9,87,20,(144,101,49))
  ellipse(c,1183,cy-11,79,17,(235,199,110))
  ellipse(c,1193,cy-8,59,12,(130,85,38))
 reveal(c,"Words could now travel by wire.",57,566,49,v,2.10,cream,serif,.62)
 text(c,"Samuel Morse to Alfred Vail",60,607,22,(194,208,173),sans,mh.smoothstep(v,2.3,2.75))
 footer(c,"SOURCE / LIBRARY OF CONGRESS",t)
def transition(c,t,old,new,at):
 # embossed sheet tracks the direction of the transmission. The live scene
 # on each side of the fold remains animated; no freeze-frame cross dissolve.
 u=mh.smoothstep(t,at-.34,at+.29)
 edge=W*(1-u)
 old(c,t)
 c.save();c.clipRect(skia.Rect.MakeXYWH(edge,0,W-edge,H));new(c,t);c.restore()
 # narrow soft fold and cast shadow along advancing page.
 if 0.01<u<.99:
  c.drawRect(skia.Rect.MakeXYWH(edge-12,20,16,H-40),P((13,22,18),.34,0,6))
  grad(c,edge,20,12,H-40,[(178,147,92),(247,231,190),(220,199,150)],None,0,False)
  line(c,edge+12,20,edge+12,H-20,(249,236,203),.36,1)
def frame(t):
 s=skia.Surface(W,H);c=s.getCanvas()
 if t<3.11:scene1(c,t)
 elif t<3.74:transition(c,t,scene1,scene2,3.45)
 elif t<6.68:scene2(c,t)
 elif t<7.31:transition(c,t,scene2,scene3,7.02)
 else:scene3(c,t)
 return mh.apply_grain(mh.surface_to_rgb(s),grain)
def audio():
 n=int(DUR*ae.SR);a=np.zeros((n,2))
 # restrained original harmonics with punctuated relay/engraving mechanics.
 a=ae.mix_stereo(a,ae.synth_chord_pad(3.8,(98,146.83,195.99,261.63),.26),0)
 a=ae.mix_stereo(a,ae.synth_chord_pad(4.0,(110,164.81,220,293.66),.27),3.25)
 a=ae.mix_stereo(a,ae.synth_chord_pad(4.0,(130.81,196,261.63,329.63),.30),6.8)
 for i,(t,d) in enumerate(PULSES):
  a=ae.mix_stereo(a,ae.synth_mechanical_click(1844+i,.42),t,.6)
  a=ae.mix_stereo(a,ae.synth_mechanical_click(1900+i,.24),t+d,.57)
 for i in range(8):
  a=ae.mix_stereo(a,ae.synth_mechanical_click(28+i,.25),4.07+i*.245,-.7+i*.20)
 for i,t in enumerate([7.24,7.49,7.71,7.92,8.09,8.30,8.47,8.62,8.82,9.03]):
  a=ae.mix_stereo(a,ae.synth_mechanical_click(i+253,.22),t,-.3)
 for t in [3.45,7.02,9.15]:
  a=ae.mix_stereo(a,ae.synth_impact(.62,.40,42),t)
  a=ae.mix_stereo(a,ae.synth_riser(.45,100,330,.17),t-.45)
 fade=np.minimum(1,np.arange(n)/(.03*ae.SR))*np.minimum(1,(n-np.arange(n))/(.35*ae.SR))
 a*=fade[:,None]
 raw=OUT/'polished-sound-raw.wav';wav=OUT/'polished-sound.wav'
 sf.write(raw,a/max(1,np.max(np.abs(a))),ae.SR,subtype='PCM_24')
 ae.master_to_lufs(raw,wav,-15)
 return wav
def main():
 p=argparse.ArgumentParser();p.add_argument('--stills',action='store_true');args=p.parse_args()
 OUT.mkdir(exist_ok=True)
 if args.stills:
  from PIL import Image
  for i,t in enumerate([.7,2.1,3.45,5.4,6.45,7.02,9.1,10.5]):
   Image.fromarray(frame(t)).save(OUT/f'polished-frame-{i}.jpg',quality=94)
  return
 wav=audio();dest=OUT/'A-Message-Without-A-Messenger-Polished.mp4'
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264','-threads','3','-preset','fast','-crf','18','-pix_fmt','yuv420p','-af','alimiter=limit=0.60:level=false:attack=3:release=65,volume=-0.6dB','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(dest)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for i in range(round(DUR*FPS)):proc.stdin.write(frame(i/FPS).tobytes())
 finally:proc.stdin.close()
 if proc.wait():raise SystemExit('Encode failed')
 print(dest)
if __name__=='__main__':main()
