# "Just dancing" - shot list. Characters face -y; yaw +90deg faces +x.
pi=math.pi; S_=lambda x:math.sin(x)
def K(t,*ks,d=.28): return keys(t,list(ks),d)
def cam(loc,aim,lens,t=0,a=.016): s=shake(t,a); return dict(cam=V(*loc)+s,aim=V(*aim)+s*.4,lens=lens)
def add(q,**k):
    for n,v in k.items(): q[n]=q.get(n,np.zeros(3) if isinstance(v,np.ndarray) else 0.)+v
    return q
# arm presets
DOWN=dict(hL=V(.28,.05,-.93),hR=V(.28,.05,-.93),cL=.35,cR=.35)
FOLD=dict(hL=V(-.45,.42,-.46),hR=V(-.42,.52,-.32),eL=V(1,-.1,-.5),eR=V(1,-.1,-.5),cL=.5,cR=.5)
HOLD=dict(hL=V(-.40,.66,-.40),hR=V(-.40,.66,-.40),eL=V(1,-.1,-.6),eR=V(1,-.1,-.6),cL=.5,cR=.5)
UP=dict(hL=V(.72,.20,.56),hR=V(.72,.20,.56),eL=V(.5,.5,-.6),eR=V(.5,.5,-.6),cL=.08,cR=.08)
WIDE=dict(hL=V(.95,.18,.20),hR=V(.95,.18,.20),eL=V(.3,.6,-.6),eR=V(.3,.6,-.6),cL=.08,cR=.08)
D1=dict(hL=V(.42,.30,.72),hR=V(.30,.50,-.30),eL=V(1,0,-.6),eR=V(1,0,-.4),hroll=.13,tr=-.2,ty=.2,nr=.2,ny=-.12,tp=-.04,np=-.06,up=-.10,sx=.14,cL=.95,cR=.95)
D2=dict(hR=V(.42,.30,.72),hL=V(.30,.50,-.30),eR=V(1,0,-.6),eL=V(1,0,-.4),hroll=-.13,tr=.2,ty=-.2,nr=-.2,ny=.12,tp=-.04,np=-.06,up=-.10,sx=-.14,cL=.95,cR=.95)
KNEEL=dict(up=-.98,fL=V(.06,.50,0),fR=V(0,-.78,0),aR=1.1)
SIT=dict(up=-1.50,fL=V(.10,1.45,-.06),fR=V(.06,1.38,-.06),aL=-.9,aR=-.8,tp=-.02)
def hop(t,v,A=.30,lift=.34,bob=.24,ph=.1):   # kid's bouncy gait, slow beat like the reference
    q=walk(t*v+ph,A,lift,bob); q["np"]=-.04+.09*S_(q["_w"]*4*pi+1); q["nr"]=.07*S_(q["_w"]*2*pi); q["tp"]=.05; return q
def trudge(t,v=.62,A=.5,lift=.30,bob=.10,ph=.2): q=walk(t*v+ph,A,lift,bob); q["tp"]=.14; q["nr"]=.05*S_(q["_w"]*2*pi); return q
def adv(q,A,k=1.): return q["_w"]*4*A*k
def dance(t,bpm=.46,m="grin"):
    n=int(t/bpm); ks=[(0,dict(D1,mouth=m))]+[(i*bpm,dict(D2 if i%2 else D1,mouth=m)) for i in range(1,n+2)]
    q=K(t,*ks,d=.2); q["up"]+=.08*abs(S_(pi*t/bpm)); q["fL"]=V(.08,0,0); q["fR"]=V(.08,0,0); return q
def s1(t):
    q=hop(t,.86); ky=2.7-adv(q,.30,.78); q.update(K(t,(0,dict(HOLD,mouth="o",ny=.0)),(.3,dict(ny=.35,mouth="talk")),(1.1,dict(ny=-.05,mouth="grin")))); q["eyes"]=blink(t,[.28,1.5]); q["np"]-=.05
    h=P(kid,q,(.42,ky,0)); lantern(kid,(.42,ky,0))
    m=trudge(t,.7,.46); m.update(FOLD); m.update(ny=-.1,np=.02,mouth="worry",eyes=blink(t,[1.0])); shiver(m,t,.024); hm=P(mom,m,(-.55,4.9-adv(m,.46),0),1,1,PLUM)
    return dict(cam((.0,ky-3.7,.72),(.0,ky+.8,1.92),26,t,.02),foc=3.7,heads=[(h,"Daughter","Mom, you're SHAKING!" if t>.3 else None),(hm,"Mom",None)],at=(.2,ky+.6),temp=-4,vis=("car",))
def s2(t):
    if t<.6: q=dict(up=-.05,tp=.12,np=.05,mouth="worry",ny=.1,fL=V(.08,0,0),fR=V(.08,0,0),**FOLD); shiver(q,t,.03)
    else:
        q=dance(t-.6,.44,"talk" if t<1.3 else "grin"); u=back(min(1,(t-.6)/.22)); 
        for a,b in((k,FOLD[k]) for k in("hL","hR","eL","eR")): q[a]=b+(q[a]-b)*u
        shiver(q,t,.006)
    q["eyes"]=blink(t,[.5,1.5]); h=P(mom,q,(-.15,2,0),1,1)
    k=hop(t,.9,.0,.22,.2); k.update(UP,yaw=-.5,ny=-.35,np=-.22,mouth="grin"); P(kid,k,(1.7,3.4,0))
    return dict(cam((-.1,-3.4+.25*t,2.0),(.2,2,2.95),24,t),heads=[(h,"Mom","Nope. Just DANCING!" if t>.6 else None)],at=(0,2),temp=-4,vis=("car",))
def s3(t):
    u=min(1,t/.46); air=.6*4*u*(1-u) if t<.46 else 0; sq=-.18*math.exp(-((t-.53)/.07)**2)
    if t<.85: q=K(t,(0,dict(UP,ny=.35,nr=.15,tr=.1,yaw=.4,mouth="grin")),(.4,dict(WIDE,yaw=0.,ny=0.,nr=-.06,tr=0.)))
    else: q=dance(t-.85,.38,"talk" if t<1.3 else "grin"); q["up"]*=.5
    q["up"]=q.get("up",0)+air+sq
    for s in "LR": q["f"+s]=V(.03,0,air*.9); q["a"+s]=.5*air
    q["eyes"]=blink(t,[.84]); h=P(kid,q,(0,1,0)); return dict(cam((.05,-2.9-.1*t,.95),(0,1,1.5),29,t+5),heads=[(h,"Daughter","Then I'll dance TOO!" if t>.85 else None)],at=(0,1),temp=-4,vis=("car",))
def s4(t):
    m=trudge(t,.7,.5); m.update(K(t,(0,DOWN),(.25,dict(hR=V(.35,.80,.35),eR=V(.6,0,-.8),cR=.2)))); m["yaw"]=pi; h=P(mom,m,(-.8,9+adv(m,.5),0),1,1)
    k=hop(t,.95); k.update(UP,yaw=pi); P(kid,k,(.9,9.2+adv(k,.3,.78),0))
    return dict(cam((1.3,3.2+.5*t,2.3),(0,20,2.9),27,t,.03),foc=7,stop=5.,heads=[(h,"Mom","See the light? Dance to it!" if t>.25 else None)],at=(0,10),vis=("goal",),temp=-9)
def s5(t):
    k=hop(t,.95); x=-1.1+adv(k,.3,.78); k.update(UP,yaw=pi/2-.35,mouth="grin"); add(k,hL=V(0,.1*S_(t*12),0)); h=P(kid,k,(x+1.5,2,0))
    m=trudge(t,.72,.5); m.update(FOLD); m.update(yaw=pi/2-.3,mouth="worry",np=.1); shiver(m,t,.02); hm=P(mom,m,(x-.6,2.5,0),1,1)
    return dict(cam((x+.5,-4.6,1.25),(x+.5,2,2.1),27,t),heads=[(h,"Daughter",None),(hm,"Mom",None)],at=(x+.4,2),temp=-11)
def s6(t):
    q=dict(FOLD,up=-.04,np=.12,mouth="worry",fL=V(-.03,0,0),fR=V(-.03,0,0)); q.update(K(t,(0,dict(FOLD,np=.14,ny=.1,mouth="worry")),(.3,dict(ny=-.12,np=-.06,nr=.1,mouth="talk")),(1.1,dict(nr=-.05,mouth="worry")))); shiver(q,t,.03); q["eyes"]=blink(t,[.25,1.2])
    h=P(kid,q,(0,1,0)); return dict(cam((.15,-1.55+.12*t,1.45),(0,1,1.55),30,t),heads=[(h,"Daughter","I'm cold..." if t>.3 else None)],at=(0,1),temp=-13)
def give(t,line,at=.35,hat=0,scarf=0,top=PLUM,kh=0,ks=0,ktop=TEAL,temp=-13,hz=.05,who="Mom",kn="Daughter",m2="grin",**kw):
    """mom kneels, dresses the kid: hands go to the kid's head/neck"""
    m=dict(KNEEL,yaw=pi/2-.55); r_=K(t,(0,dict(hL=V(-.05,.45,-.2),hR=V(-.05,.45,-.2),eL=V(.8,.1,-.6),eR=V(.8,.1,-.6),cL=.5,cR=.5,ny=-.1,np=.12,tp=.05,mouth="smile")),(.22,dict(hL=V(.12,.84,hz),hR=V(-.10,.84,hz),tp=.18,np=.05,ny=-.05,mouth="talk")),(.95,dict(hL=V(.0,.50,-.62),hR=V(-.05,.52,-.60),tp=.10,nr=.1,mouth=m2))); m.update(r_); add(m,hL=V(0,0,.05*S_(t*16)),hR=V(0,0,-.05*S_(t*16))); m["eyes"]=blink(t,[.95]); shiver(m,t,.010)
    h=P(mom,m,(-1.0,2,0),hat,scarf,top)
    k=K(t,(0,dict(DOWN,mouth="o",np=-.15,nr=0.)),(.3,dict(hL=V(.5,.2,-.6),hR=V(.5,.2,-.6),np=-.18,nr=.1,up=-.08,mouth="o")),(.95,dict(up=0.,nr=-.1,mouth="smile"))); k["yaw"]=-(pi/2-.55); k["ny"]=.1; h2=P(kid,k,(.62,1.75,0),kh and t>.3,ks and t>.3,ktop)
    return dict(cam((.05,-3.1+.15*t,1.35),(-.12,2,1.75),27,t),heads=[(h,who,line if t>at else None),(h2,kn,None)],at=(0,1.8),temp=temp,**kw)
def s7(t): return give(t,"Take it. I'm too HOT!",0.3,0,1,PLUM,1,0,temp=-13,hz=-.02)
def s8(t):
    u=(t%.5)/.5; air=.4*4*u*(1-u); q=dict(UP,up=air-.06*(air<.05),mouth="grin",nr=.14*S_(t*6.3),ny=.15*S_(t*3)); add(q,hL=V(0,0,.1*S_(t*12)))
    for s in "LR": q["f"+s]=V(.02,0,air*.9); q["a"+s]=.5*air
    h=P(kid,q,(0,1,0),1); return dict(cam((-.2,-2.6,.9),(0,1,1.55),29,t),heads=[(h,"Daughter","SO warm!" if t>.15 else None)],at=(0,1),temp=-15)
def momclose(t,hat,scarf,top,temp,text=None,seq=None,at=.2,warm=.6,y=-1.35,**kw):
    q=dict(FOLD,fL=V(.05,0,0)); q.update(K(t,*seq,d=.35)); 
    if kw.pop("cold",1): shiver(q,t,.022)
    h=P(mom,q,(0,2,0),hat,scarf,top); return dict(cam((.1,y+.22*t,3.35),(0,2,3.55),28,t,.012),heads=[(h,"Mom",text if t>at else None)],at=(0,2),temp=temp,warm=warm,**kw)
def s9(t): return momclose(t,0,1,PLUM,-18,seq=[(0,dict(mouth="smile",np=.02,ny=.25)),(.55,dict(mouth="worry",np=.16,ny=.0,nr=.08)),(1.1,dict(eyes="shut",np=.22))])
def s10(t):
    q=hop(t,.9); ky=2.6-adv(q,.3,.78); q.update(HOLD,mouth="grin",ny=.1); h=P(kid,q,(.5,ky,0),1); lantern(kid,(.5,ky,0))
    m=trudge(t,.55,.34,.2); m.update(FOLD); m.update(tp=.26,np=.02,mouth="worry",eyes=blink(t,[.3,1.0])); shiver(m,t,.03); hm=P(mom,m,(-.6,4.9-adv(m,.34),0),0,1)
    return dict(cam((.1,ky-3.8,.8),(.0,ky+.8,1.8),27,t,.03),foc=3.8,heads=[(h,"Daughter",None),(hm,"Mom",None)],at=(.2,ky+.6),temp=-22,storm=2.)
def s11(t):
    m=trudge(t,.62,.42,.14,.05,.45); m.update(DOWN); y=1.9-adv(m,.42); P(mom,m,(0,y,0),0,1); return dict(cam((1.0,y-2.5,.45),(0,y,.75),25,t,.012),heads=[],at=(0,y),temp=-24,storm=2.)
def s12(t): return give(t,"Scarf too. I'm BOILING!",0.3,0,0,PLUM,1,1,temp=-26,hz=-.52,storm=1.6)
def s13(t):
    yaw=2*pi*(1-(1-min(1,t/.7))**3); q=dict(WIDE,yaw=yaw,mouth="grin",nr=.1*S_(t*7),up=.06*abs(S_(t*9)),ny=.1); 
    if t>.75: q.update(K(t-.75,(0,dict(WIDE)),(.02,dict(hL=V(.1,.45,-.25),hR=V(.1,.45,-.25),cL=.9,cR=.9,nr=.14))))
    h=P(kid,q,(0,1,0),1,1); return dict(cam((.1,-2.5,1.1),(0,1,1.55),29,t),heads=[(h,"Daughter","You're SILLY, Mom!" if t>.5 else None)],at=(0,1),temp=-27,storm=1.4)
def s14(t): return momclose(t,0,0,PLUM,-29,seq=[(0,dict(mouth="worry",np=.06,ny=-.2)),(.4,dict(ny=.16,np=.1)),(.95,dict(np=.26,eyes="shut",nr=.1))],storm=2.)
def s15(t): return give(t,"Sweater too. Pure SUMMER!",0.3,0,0,WHITE,1,1,PLUM if t>.3 else TEAL,temp=-31,hz=-.62,storm=2.)
def s16(t):
    q=K(t,(0,dict(hL=V(-.35,.40,-.25),hR=V(-.35,.40,-.25),eL=V(1,-.1,-.5),eR=V(1,-.1,-.5),cL=.5,cR=.5,np=.18,mouth="smile",eyes="shut")),(.55,dict(np=-.06,nr=.12,mouth="talk",eyes="open")),(1.2,dict(mouth="smile",nr=-.06))); h=P(kid,q,(0,1,0),1,1,PLUM)
    return dict(cam((-.1,-1.7+.1*t,1.4),(0,1,1.55),29,t),heads=[(h,"Daughter","It smells like you." if t>.5 else None)],at=(0,1),temp=-33)
def s17(t):
    fall=max(0,t-.9); m=trudge(min(t,.9),.62,.4,.2); m.update(FOLD); m["yaw"]=pi; e=min(1,fall/.45)**2; m["up"]-=.95*e; m["tp"]=.2+.35*e; m["np"]=.3*e
    if e>0: m["fL"]=m["fL"]*(1-e)+V(.05,.45,0)*e; m["fR"]=m["fR"]*(1-e)+V(0,-.75,0)*e; m["aR"]=1.1*e
    shiver(m,t,.03); y=18+adv(m,.4); h=P(mom,m,(-.9,y,0),0,0,WHITE); k=hop(t,.95); k.update(UP,yaw=pi); P(kid,k,(.9,20+adv(k,.3,.78),0),1,1,PLUM)
    return dict(cam((-.1,13.0,1.9),(0,26,2.7),29,t,.03),foc=6.5,stop=5.,heads=[(h,"Mom",None)],at=(0,19),vis=("goal",),temp=-36,storm=2.2)
def s18(t):
    q=dict(KNEEL); q.update(K(t,(0,dict(hL=V(.3,.5,-.55),hR=V(.3,.5,-.55),tp=.5,np=.25,mouth="worry",eyes="shut",cL=.2,cR=.2)),(.5,dict(tp=.28,np=.0,eyes="open",ny=.12)),(1.1,dict(FOLD,np=-.05,ny=-.1)),d=.35)); shiver(q,t,.03); add(q,up=-.25*math.exp(-t*9)); h=P(mom,q,(0,2,0),0,0,WHITE)
    return dict(cam((.3,-2.6+.2*t,1.0),(0,2,1.85),27,t),heads=[(h,"Mom",None)],at=(0,2),temp=-36,storm=2.2)
def s19(t):
    q=K(t,(0,dict(UP,yaw=pi,mouth="grin")),(.12,dict(DOWN,yaw=2*pi+.1,mouth="o")),(.6,dict(hL=V(.5,.3,-.5),nr=.14,mouth="talk")),d=.3); q["up"]=.1*abs(S_(min(t,.3)/.3*pi)); h=P(kid,q,(0,1,0),1,1,PLUM)
    return dict(cam((.1,-2.3,1.1),(0,1,1.55),29,t),heads=[(h,"Daughter","Mom? You stopped!" if t>.45 else None)],at=(0,1),temp=-37,storm=1.6)
def s20(t):
    m=dict(KNEEL,yaw=pi/2-.6); m.update(K(t,(0,dict(hL=V(-.1,.5,-.3),hR=V(-.1,.5,-.3),eL=V(.8,.1,-.6),eR=V(.8,.1,-.6),mouth="worry",np=.1,tp=.1)),(.3,dict(hL=V(.10,.78,-.58),hR=V(-.05,.78,-.58),mouth="talk",np=.02,tp=.15)),(1.25,dict(mouth="sad",nr=.1)))); m["eyes"]=blink(t,[1.2]); shiver(m,t,.016); h=P(mom,m,(-1.0,2,0),0,0,WHITE)
    k=dict(DOWN,yaw=-(pi/2-.6),np=-.14,mouth="o",nr=.08*S_(t*2)); k["eyes"]=blink(t,[.7]); h2=P(kid,k,(.72,1.85,0),1,1,PLUM)
    return dict(cam((.05,-2.9+.2*t,1.35),(-.12,2,1.72),28,t,.012),heads=[(h,"Mom",("You dance first." if t<1.15 else "I'll watch.") if t>.25 else None),(h2,"Daughter",None)],at=(0,1.8),temp=-38,storm=1.2)
def s21(t):
    q=K(t,(0,dict(DOWN,np=-.12,mouth="worry",ny=.1)),(.3,dict(mouth="talk",nr=.12,np=-.16)),(.9,dict(mouth="o",nr=.04))); q["eyes"]=blink(t,[.25]); h=P(kid,q,(0,1,0),1,1,PLUM)
    return dict(cam((-.15,-1.25+.12*t,1.75),(0,1,1.62),30,t,.01),heads=[(h,"Daughter","Promise?" if t>.25 else None)],at=(0,1),temp=-38,storm=1.)
def s22(t):
    q=dict(KNEEL,**FOLD); q.update(K(t,(0,dict(mouth="sad",np=.06,ny=-.06)),(.3,dict(nr=.07,np=.02)),d=.4)); q["eyes"]=blink(t,[.28,1.1]); shiver(q,t,.012); h=P(mom,q,(0,2,0),0,0,WHITE)
    return dict(cam((.1,-1.1+.2*t,2.45),(0,2,2.62),29,t,.01),heads=[(h,"Mom","Promise." if t>.3 else None)],at=(0,2),temp=-38,storm=1.)
def s23(t):
    m=dict(KNEEL,**DOWN); m["yaw"]=pi; m["np"]=.05+.1*t; shiver(m,t,.012); P(mom,m,(-1.0,14,0),0,0,WHITE); k=hop(t,1.25,.36,.4,.3); k.update(UP,yaw=pi); y=17+adv(k,.36,1.3); h=P(kid,k,(1.0,y,0),1,1,PLUM)
    return dict(cam((.45,8.3,1.9),(.2,24,2.5),27,t,.012),foc=5,stop=5.,heads=[(h,"Daughter",None)],at=(0,15.5),vis=("goal",),temp=-39,storm=1.)
def crew(y):
    for n,x in(("r1",-1.5),("r2",1.6)): P(extra(n),dict(DOWN,mouth="worry",yaw=-.2*x,np=.12,fL=V(.05,0,0)),(x,y,0),1)
def s24(t):
    u=(t%.52)/.52; air=.45*4*u*(1-u); q=dict(UP,up=air,mouth="grin",nr=.1*S_(t*6),hL=V(.45,.1,.82),hR=V(.45,.1,.82),cL=1.,cR=1.)
    for s in "LR": q["f"+s]=V(.02,0,air*.9); q["a"+s]=.5*air
    h=P(kid,q,(0,35,0),1,1,PLUM); crew(37.2); return dict(cam((.1,30.9,1.1),(0,36,2.15),25,t),foc=4.2,heads=[(h,"Daughter","I MADE IT!" if t>.1 else None)],at=(0,35),vis=("goal",),temp=-39,storm=.8)
def s25(t):
    q=K(t,(0,dict(DOWN,mouth="grin")),(.1,dict(hR=V(.68,.15,.62),eR=V(1,.2,-.4),cR=.05,nr=.1,mouth="talk")),(1.1,dict(mouth="grin"))); add(q,hR=V(.16*S_(t*13),0,0),up=.05*abs(S_(t*7))); h=P(kid,q,(0,35,0),1,1,PLUM); crew(37.2)
    return dict(cam((-.1,32.2,1.35),(0,35,1.62),28,t),heads=[(h,"Daughter","Your turn, Mom!" if t>.1 else None)],at=(0,35),vis=("goal",),temp=-40,storm=.8)
def s26(t):
    q=dict(SIT,**DOWN); q.update(hL=V(.2,.35,-.75),hR=V(.2,.35,-.75)); w=K(t,(0,dict(hR=V(.42,.25,.55),eR=V(1,.2,-.4),cR=.1,np=-.02,mouth="sad")),(.95,dict(hR=V(.2,.35,-.75),eR=V(.55,.8,-.55),np=.2)),d=.6); q.update(w); 
    if t<.9: add(q,hR=V(.07*S_(t*8),0,0))
    q["eyes"]="shut" if t>1.25 else "open"; h=P(mom,q,(0,3,0),0,0,WHITE); return dict(cam((.25,-3.4+.2*t,1.0),(0,3,1.45),30,t,.01),heads=[(h,"Mom",None)],at=(0,3),temp=-40,storm=.8,warm=.3)
def s27(t):
    q=K(t,(0,dict(hR=V(.68,.15,.62),eR=V(1,.2,-.4),cR=.05,mouth="grin")),(.55,dict(hR=V(.35,.25,.3),mouth="o",np=.03)),(1.15,dict(hR=V(.28,.05,-.93),eR=V(.55,.8,-.55),mouth="worry",np=.08)),d=.45); q["hL"]=DOWN["hL"]; h=P(kid,q,(0,35,0),1,1,PLUM); crew(37.2)
    return dict(cam((0,32.9+.15*t,1.6),(0,35,1.66),29,t,.006),heads=[(h,"Daughter",None)],at=(0,35),vis=("goal",),temp=-40,mode="bw",storm=.5)
def s28(t):
    q=dict(SIT); q.update(hL=V(.2,.35,-.75),hR=V(.2,.35,-.75),cL=.3,cR=.3,np=.34,nr=.12,tp=.12,mouth="smile",eyes="shut"); h=P(mom,q,(0,3,0),0,0,WHITE)
    return dict(cam((0,-4.2-.5*t,1.5+.25*t),(0,3,1.5),29,t,.004),heads=[(h,"Mom",None)],at=(0,3),temp=-40,mode="bw",storm=.35,warm=.1)
NIGHT=dict(mode="night",warm=.12,storm=.7,temp=-4)
def s29(t):
    m=trudge(t,.68,.46,.28); m.update(DOWN); add(m,hL=V(0,.25*S_(m["_w"]*2*pi),0),hR=V(0,-.25*S_(m["_w"]*2*pi),0)); m.update(mouth="smile",tp=.05,ny=-.15); y=4.4-adv(m,.46); h=P(mom,m,(-.6,y,0),0,1,NAVY)
    k=hop(t,.9); ky=3.2-adv(k,.3,.78); k.update(FOLD,mouth="worry"); shiver(k,t,.02); h2=P(kid,k,(.75,ky,0),0,0,CREAM)
    return dict(cam((.0,y-4.9,.9),(.0,y,2.15),26,t),foc=4.4,heads=[(h,"Daughter",None),(h2,"Kid",None)],at=(0,y),title="20 years later",**NIGHT)
def s30(t):
    q=dict(FOLD); q.update(K(t,(0,dict(np=.1,mouth="worry")),(.3,dict(np=-.1,nr=.1,mouth="talk")),(1.1,dict(mouth="worry")))); shiver(q,t,.03); q["eyes"]=blink(t,[.25]); h=P(kid,q,(0,1,0),0,0,CREAM)
    return dict(cam((.1,-1.6+.1*t,1.45),(0,1,1.55),29,t),heads=[(h,"Kid","Mom, I'm cold..." if t>.3 else None)],at=(0,1),**NIGHT)
def s31(t): return give(t,"Take it. I'm too hot.",.35,0,0 if t>.3 else 1,NAVY,0,1,CREAM,hz=-.52,who="Daughter",kn="Kid",m2="smile",**NIGHT)
def s32(t):
    q=K(t,(0,dict(hL=V(-.3,.4,-.1),hR=V(-.3,.4,-.1),eL=V(1,-.1,-.5),eR=V(1,-.1,-.5),cL=.6,cR=.6,np=.05,mouth="smile")),(.25,dict(np=-.16,nr=.14,mouth="talk")),(1.05,dict(mouth="o"))); h=P(kid,q,(0,1,0),0,1,CREAM)
    return dict(cam((-.1,-1.5,1.6),(0,1,1.58),29,t),heads=[(h,"Kid","Mom, are you shaking?" if t>.2 else None)],at=(0,1),**NIGHT)
def s33(t):
    n=dict(NIGHT); n.pop("temp"); n.pop("warm"); return momclose(t,0,0,NAVY,-4,"Nope. Just dancing.",[(0,dict(mouth="worry",np=.1,ny=.12)),(.5,dict(mouth="talk",np=.0,ny=-.03)),(1.25,dict(mouth="sad",nr=.1)),(1.3,dict(nr=.1))],.5,.12,cold=t<.9,**n)
def s34(t):
    m=dance(t,.48,"grin"); h=P(mom,m,(.15,3,0),0,0,NAVY); k=dance(t+.48,.48,"grin"); k["up"]*=.6; P(kid,k,(1.65,2.6,0),0,1,CREAM)
    g=dance(t+.24,.48,"smile"); hg=P(extra("ghost"),g,(-2.0,4.0,.05)); z=.42*t
    return dict(cam((-.1,-4.6-z,1.3),(-.15,3,2.4),24,t,.01),heads=[(h,"Daughter","I never stopped, Mom." if t>.4 else None)],at=(0,3),stop=5.,**NIGHT)
SH=[(s1,2.2),(s2,2.3),(s3,1.8),(s4,1.8),(s5,1.6),(s6,1.6),(s7,1.9),(s8,1.4),(s9,1.6),(s10,1.7),(s11,1.2),(s12,1.9),(s13,1.5),(s14,1.5),(s15,1.9),(s16,1.6),(s17,1.8),(s18,1.6),(s19,1.5),(s20,2.1),(s21,1.4),(s22,1.5),(s23,1.8),(s24,1.5),(s25,1.7),(s26,1.9),(s27,1.8),(s28,1.9),(s29,2.0),(s30,1.6),(s31,2.0),(s32,1.5),(s33,2.3),(s34,3.0)]
