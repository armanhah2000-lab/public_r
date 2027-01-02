# "Nope. I'm a submarine." Water surface is z=0; people stand at z=-depth.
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

D4,D5,D6,D7=3.05,3.72,4.12,5.68
def kidin(t,tx,ty,tz,q,s=1,top=YEL,turn=0.,hat=True):   # kid stands in the tub, toward its bow
    q.setdefault("fL",V(-.02,0,0)); q.setdefault("fR",V(-.02,0,0)); q["yaw"]=q.get("yaw",0)+(0 if s>0 else pi)+turn; q["tr"]=q.get("tr",0)+.05*S_(t*1.7+1); return P(kid,q,(tx,ty-.38*s,tz-.05),hat,top)
def push(t,tx,ty,tz,depth,s=1,v=.62,A=.34,top=STR,gap=2.35,one=False,dx=0.,solo=False,**kw):  # dad wades behind, hands on the rim
    q=walk(t*v+.2,A,.25,.07); q.update(tp=.12,nr=.05*S_(t*3),yaw=0 if s>0 else pi); q.update(kw); loc=(tx+dx,ty+gap*s,-depth); q['eL']=q['eR']=V(.25,.1,-1)
    for sd,x in(("L",1),("R",-1)):
        x=x*s
        if s<0: q['h'+sd]=V(-.12,.92,.10 if not(one and sd=='R') else -.45); q['c'+sd]=.3; continue
        if solo and sd=="R": q['hR']=V(.25,.15,-.9)
        elif one and sd=="R": q['hR']=V(.0,.75,-.55)
        else: reach(dad,q,loc,sd,(tx+.48*x+dx*.35,ty+1.38*s,tz+.66),.35)
    return q,loc
def convoy(t,ty,depth,kq,s=1,dq={},hole=0,patch=0,dtop=STR,ktop=YEL,turn=0.,one=False,x=0.,ft=.72,dx=0.,solo=False):
    z=tub(x,ty,t,0 if s>0 else pi,hole,patch); hk=kidin(t,x,ty,z,kq,s,ktop,turn); q,loc=push(t,x,ty,z,depth,s,top=dtop,one=one,dx=dx,solo=solo,**dq); hd=P(dad,q,loc,False,dtop); foam(x,ty,.90,1.18,t,.20,4.); foam(x+dx,ty+2.35*s,ft,ft*.75,t,.24); return hk,hd
def bubbles(x,y,z,t,n=14,spread=.25,rate=1.1,top=-.06):
    for i,o in enumerate(BUB[:n]):
        u=((t*rate+i*.37)%1.6)/1.6; a=i*2.4; zz=z+u*(top-z); o.location=(x+spread*math.cos(a)*(.3+u)+.05*S_(t*9+i),y+spread*math.sin(a)*(.3+u),zz); k=.45+.9*((i*7)%5)/5+.5*u; o.scale=(k,k,k*.9); o.hide_render=zz>top-.02
def bubtop(x,y,t,g=1.):   # bubbles breaking at the surface
    for i in range(16): u=(t*.9+i*.137)%1; k=1.3*(1-abs(2*u-1))*max(0,g); a=i*2.4; BUB[i].location=(x+.42*((i%5)/5+.15)*math.cos(a),y+.36*((i%5)/5+.15)*math.sin(a),float(waves(np.array(x),np.array(y),t))+.02); BUB[i].scale=(k,k,k*.7); BUB[i].hide_render=k<.06
def s1(t):
    ty=2.0-.95*t; kq=K(t,(0,dict(hL=V(.60,.25,.45),hR=V(.60,.25,.45),eL=V(.5,.5,-.6),eR=V(.5,.5,-.6),cL=.1,cR=.1,np=-.04,nr=-.1,mouth="talk")),(.45,dict(nr=.14,hR=V(.30,.80,.30),eR=V(.8,0,-.6),cR=1.,iR=0.,mouth="talk",np=.0)),(1.05,dict(nr=-.08,hL=V(.7,.2,.6),hR=V(.7,.2,.6),mouth="grin",cR=.1,iR=.1)),(1.75,dict(nr=.1,ny=.1))); kq["eyes"]=blink(t,[.42,1.7])
    hk,hd=convoy(t,ty,D4-.75,kq,dq=dict(mouth="worry",np=.0,ny=-.05,eyes=blink(t,[1.1])),dx=-2.05); gauge(1.42,3.3,4,-.10)
    JK[0].location=(2.3-.1*t,5.0,.05); JK[0].rotation_euler=(.2,.3+.1*S_(t*2),.5+.2*t); JK[0].hide_render=False
    return dict(cam((.95,-3.6,1.05),(-.28,2.3,1.48),23,t,.022),foc=4.8,stop=4.,heads=[(hk,"Son","Captains NEVER look down!" if t>.12 else None),(hd,"Dad",None)],at=(0,ty+.8),temp=4)
def s2(t):
    ty=8+.8*t; hk,hd=convoy(t,ty,D4-.5,dict(UP,mouth="grin",nr=.1*S_(t*5)),s=-1,dq=dict(mouth="smile"),dx=.62)
    return dict(cam((-1.3,.9+.5*t,3.9),(.5,17,.9),25,t,.03),foc=8,stop=6.,heads=[(hk,"Son",None),(hd,"Dad","See the light, Captain?" if t>.2 else None)],at=(0,ty-1),vis=("town","boat"),temp=4,back=1,flash=.8 if .95<t<1.03 or 1.12<t<1.17 else 0)
def side(t,ty,depth,kq,dq,temp,line=None,who=0,at=.25,hole=0,one=False,camx=5.0,z=1.0,**kw):
    hk,hd=convoy(t,ty,depth,kq,dq=dq,hole=hole,one=one,solo=not one); return dict(cam((-camx,ty-.9,z),(0,ty+.92,.92),22,t),heads=[(hk,"Son",line if who==0 and t>at else None),(hd,"Dad",line if who==1 and t>at else None)],at=(0,ty+.7),temp=temp,**kw)
def s3(t):
    duck[0].location=(-1.75+.15*t,1.5-.25*t,.10); duck[1].location=(-1.75+.15*t,1.26-.25*t,.36); duck[2].location=(-1.75+.15*t,1.08-.25*t,.34)
    for o in duck: o.hide_render=False
    return side(t,2.6-.7*t,D4+.18*t,dict(HOLD,mouth="grin",np=-.05,ny=-.5,nr=.1*S_(t*4)),dict(mouth="worry",np=-.05,ny=-.75),4)
def under(t,cam_,aim,lens,heads,depth,temp,at=(0,2),a=.018,**kw): return dict(cam(cam_,aim,lens,t,a),heads=heads,at=at,depth=depth,mode=kw.pop("mode","under"),temp=temp,storm=0,stop=kw.pop("stop",2.2),**kw)
def s4(t):   # boots: the road drops away
    q=walk(t*.62+.45,.44,.20,.04); q.update(DOWN); y=1.9-adv(q,.44); P(dad,q,(0,y,-D5-.35*min(1,t/.9)**2)); bubbles(.1,y-.3,-D5+.1,t,8,.3)
    return under(t,(1.7,y-2.9,-D5+.6),(0,y,-D5+.55),25,[],D5+.35*min(1,t/.9)**2,5,at=(0,y))
def s5(t):   # kid looks back at a shorter dad
    kq=K(t,(0,dict(DOWN,mouth="o",ny=.0,np=.0)),(.15,dict(hL=V(.45,.5,-.1),ny=.35,nr=.12,np=.06,mouth="talk")),(1.0,dict(mouth="o",nr=.0)))
    return side(t,2.2-.3*t,D5,dict(kq,yaw=-1.15),dict(mouth="o" if t<.9 else "smile",np=-.10,ny=-.85),5,"Dad, you got SHORTER!",0,.2,camx=4.4,z=1.15)
def dadface(t,depth,temp,line,seq,at=.3,tilt=0.,y=-.55,one=True,lens=29,**kw):
    z=tub(.0,.0,t,0,1); TUB.hide_render=True; [setattr(o,"hide_render",True) for o in HOLE]; TB.clear()
    q=dict(DOWN,np=-.05+tilt,tp=.05); q.update(K(t,*seq,d=.3)); hd=P(dad,q,(0,2,-depth+.05*S_(t*2.4))); foam(0,2,.72 if depth<4 else .70,.62,t,.26); hz=4.38-depth
    return dict(cam((.12,y+.2*t,max(.26,hz-.12)),(0,2,hz+.12),lens,t,.014),heads=[(hd,"Dad",line if t>at else None)],at=(0,2),temp=temp,**kw)
def s6(t): return dadface(t,D5,5,"Nope. I'm a SUBMARINE.",[(0,dict(mouth="worry",ny=.2,np=.0)),(.42,dict(mouth="talk",ny=-.03,np=-.1,nr=.09)),(1.15,dict(mouth="grin",nr=-.05))],.42)
def kidfront(t,line,seq,at=.15,temp=5,ty=1.6,hole=0,ktop=YEL,dy=-1.9,**kw):
    z=tub(0,ty,t,0,hole); q=K(t,*seq); q["eyes"]=q.get("eyes") or blink(t,[.1,1.1]); hk=kidin(t,0,ty,z,q,1,ktop); foam(0,ty,.90,1.18,t,.2,4.); nm=kw.pop("name","Son")
    return dict(cam((.14,dy+.15*t,1.15),(0,ty-.3,1.52),29,t,.016),heads=[(hk,nm,line if t>at else None)],at=(0,ty),temp=temp,**kw)
def s7(t):
    r=kidfront(t,"SUBMARINE DAD!",[(0,dict(UP,mouth="grin",nr=.1)),(.45,dict(hL=V(.45,.1,.82),hR=V(.45,.1,.82),cL=1.,cR=1.,nr=-.14)),(.9,dict(UP,nr=.12))]); return r
def s8(t):   # crack bursts in the floor of the tub
    z=tub(0,1.6,t,0,t>.28); q=dict(DOWN,up=-.02); kidin(t,0,1.6,z,q); 
    if t>.28:
        for i,o in enumerate(JET):
            u=((t*2.1+i/90)%1); a=i*2.399; v0=1.5+.5*((i*13)%7)/7; s_=.10+.34*((i*5)%9)/9; o.location=(.18+s_*u*math.cos(a),2.02+s_*u*math.sin(a),z-.06+v0*u*.9-1.5*u*u*.9); k=.6+.9*((i*3)%5)/5; o.scale=(k,k,k*1.3); o.hide_render=o.location[2]<z-.06
        p_=GRP["pud"][0]; p_.location=(0,1.6,z-.06+.05*min(1,(t-.28)/.9)); p_.hide_render=False
    return dict(cam((-.25,3.9-.15*t,2.15),(.10,1.75,.02),30,t,.03 if .28<t<.6 else .012),heads=[],at=(0,1.8),temp=5,back=1,stop=3.5)
def s9(t): return kidfront(t,"My ship has a hole!",[(0,dict(hL=V(.5,.3,.3),hR=V(.5,.3,.3),cL=.1,cR=.1,mouth="o",np=.2)),(.3,dict(np=-.05,nr=.13,mouth="talk",hL=V(.1,.55,.15),hR=V(.1,.55,.15))),(1.05,dict(mouth="worry",nr=-.08))],.25,hole=1)
def plug(t,t0=.45,slip=None,mode="under",temp=5,cam_=(-.55,.15,-2.15)):   # from below: a hand covers the crack
    z=tub(0,1.6,t,0,1); loc=(.42,3.15,-D5+.12); q=dict(DOWN,tp=.10,np=-.05,mouth="worry",hL=V(.2,.3,-.8)); e=back(min(1,max(0,t-t0)/.24),1.2) if t>t0 else 0.
    if slip is not None and t>slip: u=min(1,(t-slip)/.8); e=1-u*u
    a,b=V(.75,2.7,-1.35),V(.03,1.98,-.60); reach(dad,q,loc,"R",a+(b-a)*e,.05 if e>.6 else .45); q["eR"]=V(.3,.1,-1); P(dad,q,loc)
    if e<.6: bubbles(.18,2.02,-1.5,t,16,.35,1.7,-.26)
    return under(t,cam_,(.22,2.05,-.30),27,[],5.,temp,at=(0,2),mode=mode,fill=150,stop=4.)
def s10(t): return plug(t,.5)
def s11(t): return side(t,2.3-.25*t,D5+.1,dict(HOLD,yaw=-1.1,ny=.2,mouth="smile"if t>.5 else "o",np=.05),dict(mouth="talk" if .25<t<1. else "grin",np=-.12,ny=-.9,nr=.1),5,"Fixed it, Captain.",1,.25,1,True,camx=4.2,z=.85)
def s12(t):   # gauge: 5 -> 6
    u=min(1,t/1.1); u=u*u*(3-2*u); gauge(0,2,4.85+1.2*u); foam(0,2.05,.72,.2,t,.22); JK[1].location=(1.5-.5*t,2.9,.03); JK[1].rotation_euler=(.05,.04*S_(t*3),.5); JK[1].hide_render=False
    return dict(cam((.25,-1.3+.15*t,.62),(.05,2,.62),29,t,.012),heads=[],at=(0,2),temp=5 if t<.75 else 6,flash=.9 if .5<t<.58 or .68<t<.72 else 0)
def s13(t):   # tiptoe
    e=min(1,t/.7); q=dict(DOWN,up=.16*e,aL=.75*e,aR=.75*e,fL=V(0,0,.20*e),fR=V(0,.06,.20*e)); P(dad,q,(0,2,-D6)); bubbles(.3,2,-D6+.2,t,6,.4); return under(t,(2.3,.2,-D6+.5),(0,2,-D6+.62),27,[],D6,6)
def s14(t):
    ty=17+.8*t; hk,hd=convoy(t,ty,D6-.1,dict(HOLD,mouth="grin",np=-.05),s=-1,dq=dict(np=-.25),hole=1,one=True,ft=.66,dx=.35)
    return dict(cam((-1.0,10.0+.5*t,2.7),(.55,28,1.3),26,t,.03),foc=7.5,stop=6.,heads=[(hk,"Son","Almost there!" if t>.15 else None),(hd,"Dad",None)],at=(0,ty-1),vis=("town","boat"),temp=6,back=1)
def s15(t): return dadface(t,D6-.12,6,"Submarines go under now.",[(0,dict(mouth="worry",np=-.20)),(.3,dict(mouth="talk",np=-.30,nr=.07)),(1.25,dict(mouth="smile",nr=-.03))],.3,y=-.9)
def s16(t): return kidfront(t,"For how long?",[(0,dict(DOWN,mouth="o",np=.08)),(.15,dict(mouth="talk",np=.12,nr=.14)),(.85,dict(mouth="worry",nr=.05))],.15,6,hole=1,dy=-1.3)
def s17(t): return dadface(t,D6-.05,6,"Count to ten.",[(0,dict(mouth="sad",np=-.28)),(.25,dict(mouth="talk",nr=.06)),(.85,dict(mouth="sad",nr=-.02))],.25,y=-.35)
def s18(t):   # deep breath, gone
    e=max(0,min(1,(t-.6)/.7)); e=e*e*(3-2*e); q=dict(np=-.25+.15*e,mouth="o" if t<.5 else "smile",eyes="shut" if t>.5 else "open",up=.10*min(1,t/.4)); q=dict(DOWN,**q); hd=P(dad,q,(0,2,-D6+.1-1.6*e)); foam(0,2,.70,.62,t,.26) if e<.5 else bubtop(0,2,t,1-.5*(t-1.1))
    return dict(cam((.1,-1.75+.15*t,.75),(0,2,.42),29,t,.012),heads=[(hd,"Dad",None)] if e<.55 else [],at=(0,2),temp=6 if t<.95 else 7)
def count(t,ty,nums,step,**kw):
    n=min(len(nums)-1,int(t/step)); return nums[n],n,t-n*step
def s19(t):
    l,n,u=count(t,0,["ONE!","TWO!","THREE!"],.5); s_=1 if n%2 else -1; r=kidfront(t,l,[(0,dict(hR=V(.42,.25,.72),eR=V(1,0,-.6),cR=1.,iR=0.,hL=V(.35,.3,-.7),mouth="talk",nr=-.1)),(.5,dict(nr=.12)),(1.0,dict(nr=-.1,mouth="grin"))],0.,7,hole=1); return r
def carry(t,depth=D7,v=.55,ghost=False,mode="under",temp=7,mouth="worry",np_=-.1,x=-2.9,y0=2.4,kidtop=YEL,still=False,line=None):
    q=walk(t*v+.2,.0 if still else .42,0. if still else .22,0. if still else .05); ty=y0-(0 if still else adv(q,.42)); z=tub(0,ty,t,0,1-ghost,ghost); ch=extra("ghost") if ghost else dad; q.update(tp=-.02,np=np_,mouth=mouth,up=q["up"]); loc=(0,ty+.40,-depth+.05)
    for sd,s_ in(("L",1),("R",-1)): reach(ch,q,loc,sd,(.50*s_,ty+.25,-.60),.02)
    q["eL"]=q["eR"]=V(1,.1,-.3); h=P(ch,q,loc); kidin(t,0,ty,z,dict(HOLD,mouth="grin"),1,kidtop); return ty,h
def s20(t):   # the picture of the film: dad on the sea bed holding the tub up
    ty,h=carry(t); bubbles(.1,ty,-1.5,t,9,.3); return under(t,(-2.5,ty-5.3+.3*t,-4.4),(0,ty+.3,-2.55),25,[(h-V(0,0,.0),"Dad",None)],D7,7,at=(0,ty),stop=5.)
def s21(t):
    l,n,u=count(t,0,["FOUR!","FIVE!","SIX!"],.44); return kidfront(t,l,[(0,dict(UP,mouth="talk",nr=.1)),(.44,dict(nr=-.12,hL=V(.45,.1,.82),hR=V(.45,.1,.82))),(.88,dict(UP,nr=.12,mouth="grin"))],0.,7,hole=1,dy=-1.5)
def s22(t): r=plug(t,-1,None,temp=7,cam_=(.15,.55,-1.6)); return r
def s23(t):   # face under water
    ty=2; z=tub(0,ty,t,0,1); q=dict(tp=-.02,np=-.12,mouth="worry"); q.update(K(t,(0,dict(mouth="worry",np=-.12,ny=.1)),(.5,dict(eyes="shut",np=-.02)),(1.0,dict(eyes="open",np=-.2,mouth="o"))))
    loc=(0,ty+.4,-D7+.05)
    for sd,s_ in(("L",1),("R",-1)): reach(dad,q,loc,sd,(.50*s_,ty+.25,-.60),.02)
    shiver(q,t,.012); h=P(dad,q,loc); 
    if t>.9: bubbles(0,ty-.35,-1.3,t,16,.3,1.5,-.3)
    return under(t,(.15,-.75+.15*t,-1.55),(0,2.2,-1.22),28,[(h,"Dad",None)],D7,7)
def s24(t):   # tub glides to the light by itself
    l,n,u=count(t,0,["SEVEN!","EIGHT!"],.7); ty=25+1.1*t; z=tub(0,ty,t,pi,1); h=kidin(t,0,ty,z,dict(UP,mouth="talk",nr=.1*S_(t*6)),-1); foam(0,ty,.9,1.18,t,.25,4.); return dict(cam((1.1,19.8+.6*t,1.75),(0,34,1.75),29,t,.02),foc=6,stop=5.,heads=[(h,"Son",l)],at=(0,ty),vis=("town","boat"),temp=7,back=1)
def crew(md="worry"):
    for n,x in(("r1",-1.35),("r2",1.45)): P(extra(n),dict(DOWN,mouth=md,yaw=-.2*x,np=.2,tp=.10,fL=V(.05,0,0)),(x,40.5,.15),True)
def arrive(t,line,seq,at=0.,mode="dusk",cy=33.2,cz=1.25,az=1.95,lens=26,temp=7,names=True,**kw):
    z=tub(0,37.6,t,0,1); q=K(t,*seq); h=kidin(t,0,37.6,z,q); foam(0,37.6,.9,1.18,t,.2,4.); crew(); return dict(cam((.08,cy+.12*t,cz),(0,38,az),lens,t,.012),foc=37.3-cy,heads=[(h,"Son",line if t>=at else None)],at=(0,37.6),vis=("town","boat"),temp=temp,mode=mode,**kw)
def s25(t): return arrive(t,"NINE!" if t<.6 else "TEN!",[(0,dict(HOLD,mouth="talk",nr=-.1)),(.6,dict(hL=V(.45,.1,.82),hR=V(.45,.1,.82),cL=1.,cR=1.,nr=.1,mouth="grin"))])
def s26(t): return arrive(t,"You can come up, Dad!",[(0,dict(DOWN,mouth="o")),(.1,dict(hR=V(.72,.15,.60),eR=V(1,.2,-.4),cR=.05,nr=.12,mouth="talk",np=.05)),(1.1,dict(mouth="grin",nr=-.05))],.1,cy=34.4,cz=1.45,az=1.62,lens=28)
def s27(t):   # nobody there
    for i in range(0,10): u=(t*.5+i*.1)%1; BUB[i].location=(.25*math.cos(i*2.4),4.5+.3*S_(i*2.4),.03+.02*S_(t*9+i)); k=(1.5*(1-abs(2*u-1)))*max(0,1-t/1.5); BUB[i].scale=(k,k,k*.7); BUB[i].hide_render=k<.05
    foam(0,4.5,.35+.5*t,.3+.4*t,t,.16); return dict(cam((0,-1.2+.3*t,1.5),(0,5.5,.55),29,t,.01),heads=[],at=(0,4.5),temp=7,storm=.7)
def s28(t): return plug(t,-1,.45,temp=7,cam_=(-.45,.35,-1.9))
def s29(t):
    q=[(0,dict(hR=V(.72,.15,.60),eR=V(1,.2,-.4),cR=.05,hL=DOWN["hL"],mouth="grin")),(.55,dict(hR=V(.45,.3,.1),mouth="o",np=.06)),(1.2,dict(hR=V(.28,.05,-.93),eR=V(.55,.8,-.55),mouth="worry",np=.1))]; return arrive(t,None,q,mode="bw",cy=35.0,cz=1.55,az=1.66,lens=29,storm=.5)
def s30(t): return arrive(t,"Eleven... twelve...",[(0,dict(HOLD,mouth="worry",np=.16,ny=-.1)),(.35,dict(mouth="talk",nr=.1,np=.10)),(1.3,dict(mouth="o",nr=.04))],.35,mode="bw",cy=33.0+0,cz=1.5,az=2.0,lens=28,storm=.35)
def s31(t):   # empty water, the tub alone in the rain
    z=tub(.1,3.4,t,.35,1); foam(.1,3.4,.9,1.18,t,.2,4.); return dict(cam((0,-1.8-.3*t,1.9),(0,4.2,.75),29,t,.005),heads=[],at=(0,3.4),mode="bw",temp=7,storm=.35)
NI=dict(mode="night",warm=.15,storm=0,temp=3)
def s32(t):
    ty=2.5-.55*t; hk,hd=convoy(t,ty,D4-.75,dict(UP,mouth="grin",nr=.1*S_(t*4)),dq=dict(mouth="smile",np=-.02),patch=1,dtop=NAVY,ktop=CREAM,dx=-2.05)
    return dict(cam((.80,-3.45,1.0),(-.50,2.3,1.5),23,t),foc=4.8,stop=4.,heads=[(hk,"Kid",None),(hd,"Son",None)],at=(0,ty+.8),title="20 years later",**NI)
def s33(t):
    hk,hd=convoy(t,2.2-.2*t,D5-.1,dict(K(t,(0,dict(DOWN,mouth="o")),(.15,dict(hL=V(.45,.5,-.1),ny=.35,nr=.12,np=.06,mouth="talk")),(1.,dict(mouth="o"))),yaw=-1.15),dq=dict(mouth="o",np=-.10,ny=-.85),solo=True,patch=1,dtop=NAVY,ktop=CREAM); ty=2.2-.2*t; n=dict(NI,temp=5)
    return dict(cam((-4.4,ty-.9,1.15),(0,ty+.92,.92),22,t),heads=[(hk,"Kid","Dad, you got SHORTER!" if t>.15 else None),(hd,"Son",None)],at=(0,ty+.7),**n)
def nf(t,line,seq,at): 
    n=dict(NI); n.pop("temp"); r=dadface(t,D5-.25,5,line,seq,at,y=-.5,**n); return r
def s34(t):
    dad.top.data.materials[0]=NAVY; r=nf(t,"Nope. I'm a submarine.",[(0,dict(mouth="worry",np=.06,ny=.1)),(.5,dict(mouth="talk",np=-.06,ny=-.02)),(1.35,dict(mouth="sad",nr=.08))],.5); r["heads"]=[(r["heads"][0][0],"Son",r["heads"][0][2])]; return r
def s35(t):
    dad.top.data.materials[0]=NAVY; r=nf(t,"You can come up now, Dad.",[(0,dict(mouth="sad",np=.22,ny=-.12,eyes="shut")),(.4,dict(mouth="talk",np=.14,eyes="open")),(1.5,dict(mouth="sad",nr=.06))],.4); r["heads"]=[(r["heads"][0][0],"Son",r["heads"][0][2])]; return r
def s36(t):   # below: he is still holding it - and finally lets go
    f=1-max(0,min(1,(t-1.3)/1.2)); g=extra("ghost"); g.gm.node_tree.nodes["FADE"].inputs[1].default_value=f; g.fm.inputs["Alpha"].default_value=.9*f; ty,h=carry(t,ghost=True,mode="nunder",still=True,mouth="smile",np_=-.05,kidtop=CREAM,depth=D7-.1*0)
    q=dict(DOWN,fL=V(0,0,0)); loc=(0,ty+2.5,-D7+.9); q["up"]=0; P(dad,q,loc,False,NAVY); bubbles(0,ty+.2,-2.,t,10 if t>1.2 else 4,.4,.8)
    return under(t,(-2.7,ty-5.2-.25*t,-3.9),(0,ty+.7,-2.45),24,[],D7,5,at=(0,ty),mode="nunder",stop=6.)
SH=[(s1,2.3),(s2,1.7),(s3,1.4),(s4,1.3),(s5,1.5),(s6,1.8),(s7,1.3),(s8,1.4),(s9,1.5),(s10,1.5),(s11,1.5),(s12,1.4),(s13,1.2),(s14,1.5),(s15,1.8),(s16,1.2),(s17,1.4),(s18,1.7),(s19,1.6),(s20,2.2),(s21,1.4),(s22,1.0),(s23,1.6),(s24,1.4),(s25,1.5),(s26,1.6),(s27,1.6),(s28,1.6),(s29,1.9),(s30,2.1),(s31,1.6),(s32,1.9),(s33,1.5),(s34,2.2),(s35,2.4),(s36,2.9)]
