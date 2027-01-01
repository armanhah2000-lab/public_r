import bpy,numpy as np,math,os,tempfile
from skimage.measure import marching_cubes
from PIL import Image,ImageDraw
V=lambda *a:np.array(a,float)
nz=lambda v:v/(np.linalg.norm(v)+1e-9)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def rbox(p,c,h,r):
    q=np.abs(p-c)-(np.array(h)-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def limb(p,a,b,ra,rb,F,n=2.8):
    d=b-a; L=np.linalg.norm(d); t=np.clip((p-a)@d/L**2,0,1); q=p-(a+t[...,None]*d)
    l=np.stack([np.abs(q@F[:,i]) for i in range(3)],-1); return (l**n).sum(-1)**(1/n)-(ra+(rb-ra)*t)
def frame(d,pole):
    z=nz(d); x=nz(pole-(pole@z)*z); return np.stack([x,np.cross(z,x),z],1)
def R(ax,a):
    c,s=math.cos(a),math.sin(a); i,j={'x':(1,2),'y':(2,0),'z':(0,1)}[ax]; m=np.eye(3); m[i,i]=m[j,j]=c; m[i,j]=-s; m[j,i]=s; return m
def M(Ro,t): m=np.eye(4); m[:3,:3]=Ro; m[:3,3]=t; return m
def mesh_sdf(f,lo,hi,res):
    ax=[np.arange(l,h,res) for l,h in zip(lo,hi)]; g=np.stack(np.meshgrid(*ax,indexing="ij"),-1)
    v,fa,_,_=marching_cubes(f(g),0,spacing=(res,)*3); return v+np.array(lo),fa[:,::-1]
# ---------- faces (own drawing)
INK=(20,22,32,255)
def draw_face(fn,mouth,eyes,brow,kid,female):
    Q=2; k=1024*Q; im=Image.new("RGBA",(k,k),(20,22,32,0)); d=ImageDraw.Draw(im); I=(14,15,20,255)
    def stroke(pts):  # variable-width ink line
        for (x,y,w),(x2,y2,w2) in zip(pts,pts[1:]):
            n=max(2,int(math.hypot(x2-x,y2-y)/3))
            for j in range(n+1):
                t=j/n; X,Y,r=x+(x2-x)*t,y+(y2-y)*t,(w+(w2-w)*t)/2; d.ellipse([(X-r)*Q,(Y-r)*Q,(X+r)*Q,(Y+r)*Q],fill=I)
    def curve(f,n=40): return [f(i/n) for i in range(n+1)]
    ey=448; ew=118; eh=44 if kid else 38
    for s in(-1,1):
        cx=512+s*196
        # long soft brow, thick near the nose, tapering out
        stroke(curve(lambda t:(cx+s*(-112+238*t), ey-112-22*math.sin(math.pi*min(1,t*.95+.05))+brow*(34-58*t)*-1, 6+33*math.sin(math.pi*min(1,t*.8+.16))**.8)))
        X=lambda t:cx+s*(-ew+2*ew*t)
        up=curve(lambda t:(X(t),ey+10-16*t-eh*1.05*math.sin(math.pi*t**.85)**.7)); lo=curve(lambda t:(X(t),ey+10-16*t+eh*.55*math.sin(math.pi*t)))
        if eyes=="shut":
            stroke([(x,y+eh*.55,4+9*math.sin(math.pi*i/40)) for i,(x,y) in enumerate(lo)]); continue
        poly=[(x*Q,y*Q) for x,y in up+lo[::-1]]; d.polygon(poly,fill=(246,249,255,255))
        m=Image.new("L",(k,k),0); ImageDraw.Draw(m).polygon(poly,fill=255); ir=Image.new("L",(k,k),0); r=eh*.98; ix=cx-s*8
        ImageDraw.Draw(ir).ellipse([(ix-r*1.05)*Q,(ey-8-r)*Q,(ix+r*1.05)*Q,(ey-8+r)*Q],fill=255)
        from PIL import ImageChops; im.paste(I,(0,0),ImageChops.multiply(m,ir)); d=ImageDraw.Draw(im); d.ellipse([(ix+6)*Q,(ey-26)*Q,(ix+24)*Q,(ey-10)*Q],fill=(246,249,255,255))
        stroke([(x,y,10+11*(i/40)) for i,(x,y) in enumerate(up)]); stroke([(x,y,8) for x,y in lo[3:38]])
        stroke([(x,y-20,2+5*math.sin(math.pi*i/24)) for i,(x,y) in enumerate(up[9:34])])
    mx,my=512,748
    if mouth=="grin":
        top=curve(lambda t:(mx-176+352*t,my-52+16*math.sin(math.pi*t))); bot=curve(lambda t:(mx-176+352*t,my-52+176*math.sin(math.pi*t)**.62))
        d.polygon([(x*Q,y*Q) for x,y in top+bot[::-1]],fill=I); stroke([(x,y,12) for x,y in top]); stroke([(mx-192,my-62,5),(mx-176,my-50,12)]); stroke([(mx+192,my-62,5),(mx+176,my-50,12)])
    elif mouth=="talk":
        top=curve(lambda t:(mx-128+256*t,my+8-44*math.sin(math.pi*t)**.9)); bot=curve(lambda t:(mx-128+256*t,my+8+46*math.sin(math.pi*t)**.8)); d.polygon([(x*Q,y*Q) for x,y in top+bot[::-1]],fill=I)
    elif mouth=="o": d.ellipse([(mx-66)*Q,(my-48)*Q,(mx+66)*Q,(my+50)*Q],fill=I)
    elif mouth=="smile": stroke(curve(lambda t:(mx-176+352*t,my-30+52*math.sin(math.pi*t),8+11*math.sin(math.pi*t)))); stroke([(mx-182,my-44,5),(mx-174,my-20,8)])
    elif mouth=="sad":
        stroke(curve(lambda t:(mx-140+280*t,my-14+34*math.sin(math.pi*t),7+10*math.sin(math.pi*t))))
        for s in(-1,1): d.line([((512+s*250)*Q,(ey+40)*Q),((512+s*262)*Q,(ey+190)*Q)],fill=(120,150,200,255),width=9*Q); d.ellipse([(512+s*262-13)*Q,(ey+180)*Q,(512+s*262+13)*Q,(ey+214)*Q],fill=(120,150,200,255))
    elif mouth=="worry": stroke(curve(lambda t:(mx-135+270*t,my+15*math.sin(t*9.2+.4)+14*(2*t-1)**2,8+11*math.sin(math.pi*t))))
    im.resize((1024,1024),Image.LANCZOS).save(fn)
# ---------- materials
SKIN=(.64,.78,.92)
def mat(n,col,r=.5,knit=0,band=None,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; N=nt.nodes.new; L=nt.links.new
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=r
    if em: b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=em
    if knit or band:
        at=N("ShaderNodeAttribute"); at.attribute_name="kn"; sp=N("ShaderNodeSeparateXYZ"); L(at.outputs["Vector"],sp.inputs[0])
        def ma(op,a,bb=None):
            q=N("ShaderNodeMath"); q.operation=op
            for i,x in enumerate((a,bb)):
                if x is None: continue
                if isinstance(x,(int,float)): q.inputs[i].default_value=x
                else: L(x,q.inputs[i])
            return q.outputs[0]
        if knit:
            col_=ma("PINGPONG",ma("MULTIPLY",sp.outputs[0],knit),1.)       # 0..1 zigzag across
            rows=ma("SINE",ma("ADD",ma("MULTIPLY",sp.outputs[1],knit*5.2),ma("MULTIPLY",col_,2.6)))
            edge=ma("SINE",ma("MULTIPLY",col_,3.1416)); h=ma("ADD",ma("MULTIPLY",rows,.75),ma("POWER",edge,.5))
            bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.9; bp.inputs["Distance"].default_value=.045; L(h,bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
            mx=N("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs["A"].default_value=(*[c*.45 for c in col],1); mx.inputs["B"].default_value=(*col,1)
            L(ma("MINIMUM",ma("ADD",ma("MULTIPLY",rows,.38),ma("MULTIPLY",edge,1.1)),1.),mx.inputs["Factor"]); out=mx.outputs["Result"]
            if band:
                lo,hi,bc=band; f=ma("MULTIPLY",ma("GREATER_THAN",sp.outputs[2],lo),ma("LESS_THAN",sp.outputs[2],hi))
                m2=N("ShaderNodeMix"); m2.data_type="RGBA"; L(f,m2.inputs["Factor"]); L(out,m2.inputs["A"]); m2.inputs["B"].default_value=(*bc,1); out=m2.outputs["Result"]
            L(out,b.inputs["Base Color"])
    return m
def skin_mat():
    m=mat("skin",SKIN,.5); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value=0; return m
def face_mat():
    m=mat("face",SKIN,.68); nt=m.node_tree; b=nt.nodes["Principled BSDF"]; t=nt.nodes.new("ShaderNodeTexImage"); t.extension="CLIP"; t.name="FACE"; b.inputs["Specular IOR Level"].default_value=.12
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs["A"].default_value=(*SKIN,1)
    at=nt.nodes.new("ShaderNodeAttribute"); at.attribute_name="kn"; nt.links.new(at.outputs["Vector"],t.inputs[0])
    nt.links.new(t.outputs["Alpha"],mx.inputs["Factor"]); nt.links.new(t.outputs["Color"],mx.inputs["B"]); nt.links.new(mx.outputs["Result"],b.inputs["Base Color"]); return m
# ---------- characters
ADULT=dict(hz=2.05,hx=.35,th=.92,sh=.83,lr=.335,tz=2.88,th_=(.70,.44,.86),sz=3.45,sx=.86,ua=.80,fa=.74,ar=.285,hand=.44,neck=3.72,hd=(.64,.62,.68),boot=.40,kn=18,scale=1.)
KID=dict(hz=.80,hx=.25,th=.31,sh=.29,lr=.245,tz=1.27,th_=(.49,.36,.50),sz=1.55,sx=.54,ua=.44,fa=.38,ar=.20,hand=.30,neck=1.72,hd=(.64,.60,.655),boot=.30,kn=21,scale=.78)
class Char:
    def __init__(s,name,P,top,legs,boot,kid=False,female=False,scarf=None,hat=None):
        s.P=P; s.name=name; s.parts=[]; p=P
        s.faces={}
        for mo in("grin","talk","o","smile","worry","sad"):
            for e in("open","shut"):
                fn=os.path.join(tempfile.gettempdir(),f"face_{os.getpid()}_{name}_{mo}_{e}.png"); draw_face(fn,mo,e,{"worry":.9,"talk":.25,"o":.4,"smile":.25,"sad":1.}.get(mo,.0),kid,female); s.faces[mo,e]=bpy.data.images.load(fn)
        s.rest=s.solve(dict(rest=1)); g=s.rest; J=s.J
        Rm=p["ar"]; T=V(0,0,p["tz"]); H=p["th_"]; res=.042 if not kid else .032
        rot=lambda k:g[k][:3,:3]
        # top
        hemf=lambda q:rbox(q,V(0,0,p["tz"]-H[2]*.93),(H[0]*1.04,H[1]*1.07,H[2]*.16),H[2]*.13)
        parts={"chest":lambda q:np.minimum(rbox(q,T,H,min(H)*.72),hemf(q))}
        for sd in "LR":
            parts["ua"+sd]=lambda q,sd=sd:limb(q,J["S"+sd],J["E"+sd],Rm*1.1,Rm*.97,rot("ua"+sd)); parts["fa"+sd]=lambda q,sd=sd:limb(q,J["E"+sd],J["W"+sd]-nz(J["W"+sd]-J["E"+sd])*Rm*.55,Rm*.97,Rm*.86,rot("fa"+sd))
        col=lambda q:limb(q,V(0,0,p["neck"]-.25*H[2]),V(0,0,p["neck"]-.02),H[0]*.80,H[0]*.66,np.eye(3))
        def top_f(q):
            d=smin(parts["chest"](q),col(q),.12)
            hem=hemf(q); d=smin(d,hem,.03)
            for sd in "LR":
                a=smin(parts["ua"+sd](q),parts["fa"+sd](q),.05)
                w=J["W"+sd]; u=nz(w-J["E"+sd]); cuff=limb(q,w-u*Rm*.62,w-u*Rm*.35,Rm*.93,Rm*.93,rot("fa"+sd)); d=smin(d,smin(a,cuff,.02),.26 if not kid else .15)
            return d
        X=p["sx"]+p["ua"]+p["fa"]+.3; s.top=s.add(top_f,(-X,-.9,p["tz"]-H[2]-.25),(X,.9,p["neck"]+.3),res,parts,top,.06,split=("chest","hips",p["tz"]-H[2]*.45,H[2]*.5))
        # pants
        lp={"hips":lambda q:rbox(q,V(0,0,p["hz"]+.05),(p["hx"]+p["lr"]*.97,p["lr"]*1.12,p["lr"]*.9),p["lr"]*.7)}
        for sd in "LR":
            lp["th"+sd]=lambda q,sd=sd:limb(q,J["H"+sd],J["K"+sd],p["lr"],p["lr"]*.93,np.eye(3)); lp["sh"+sd]=lambda q,sd=sd:limb(q,J["K"+sd],J["A"+sd],p["lr"]*.93,p["lr"]*.9,np.eye(3))
        def leg_f(q):
            d=lp["hips"](q)
            l=smin(lp["thL"](q),lp["shL"](q),.05); r=smin(lp["thR"](q),lp["shR"](q),.05)
            return np.maximum(smin(d,np.minimum(np.maximum(l,.012-q[...,0]),np.maximum(r,.012+q[...,0])),.05),p["boot"]*.95-q[...,2])
        s.add(leg_f,(-1,-.7,0),(1,.7,p["hz"]+.6),res*.95,lp,legs,.05)
        for sd,x in(("L",1),("R",-1)):
            b=p["boot"]; c=V(x*p["hx"],0,0)
            f=lambda q,c=c:np.maximum(smin(limb(q,c+V(0,.02,b*.5),c+V(0,.02,b*1.15),b*.93,b*.92,np.eye(3)),rbox(q,c+V(0,-b*.38,b*.42),(b*.86,b*1.25,b*.46),b*.4),.12),.0-q[...,2])
            s.add(f,(c[0]-b*1.2,-b*2,-.06),(c[0]+b*1.2,b*1.2,b*2.2),res*.9,{"ft"+sd:f},boot,.05)
            # hand in hand-local space then placed in rest
            h=p["hand"]; fp={}
            fp["hn"+sd]=lambda q:rbox(q,V(0,0,h*.42),(h*.46,h*.25,h*.45),h*.22)
            for i,xx in enumerate((.33,.11,-.11,-.33)):
                l=(.5,.58,.54,.42)[i]; fp[f"f{i}"]=lambda q,xx=xx,l=l:limb(q,V(xx*h,0,h*.72),V(xx*h*1.18,0,h*(.82+l)),h*.135,h*.115,np.eye(3),2.2)
            thb=lambda q:limb(q,V(h*.3,-0*h,h*.28),V(h*.82,-.08*h,h*.72),h*.16,h*.125,np.eye(3),2.2)
            def hf(q):
                d=smin(fp["hn"+sd](q),thb(q),.05*h/.3)
                fs=fp["f0"](q)
                for i in(1,2,3): fs=np.minimum(fs,fp[f"f{i}"](q))
                d=smin(d,fs,.05*h/.3); return smin(d,limb(q,V(0,0,-h*.45),V(0,0,h*.2),h*.3,h*.3,np.eye(3)),.05)
            v,fa=mesh_sdf(hf,(-h*1.1,-h*.6,-h*.8),(h*1.2,h*.6,h*1.7),h*.055)
            t=np.clip((v[:,2]-h*.66)/(h*.16),0,1)*(v[:,0]<h*.52); t2=np.clip((v[:,2]-h*1.02)/(h*.14),0,1)*t
            ix=(v[:,0]>h*.235)*1.; W={"hn"+sd:1-t,"fk"+sd:(t-t2)*(1-ix),"fe"+sd:t2*(1-ix),"ik"+sd:(t-t2)*ix,"ie"+sd:t2*ix}
            m=g["hn"+sd]; v=v@m[:3,:3].T+m[:3,3]; s.raw(v,fa,W,skin_mat(),np.zeros_like(v))
        # head
        a,b,c=p["hd"]; hc=V(0,0,p["neck"]+c*.93)
        e0=a*.50
        def hf(q):
            r=(np.abs(q[...,0]/a)**2.25+np.abs(q[...,1]/b)**2.25)**(1/2.25)*a; zs=q[...,2]-hc[2]; z=np.abs(zs); er=np.where(zs<0,a*.66,a*.50); r=r+np.maximum(-zs/c,0)*a*.05; u=np.maximum(r-(a-er),0)/er; w=np.maximum(z-(c-er),0)/er
            return np.maximum((u**2.3+w**2.3)**(1/2.3)-1,np.maximum(r-a,z-c)/er)*er
        v,fa=mesh_sdf(hf,(-a*1.1,-b*1.1,hc[2]-c*1.1),(a*1.1,b*1.1,hc[2]+c*1.1),.03)
        ang=np.arctan2(v[:,0]/a,-v[:,1]/b); uv=np.stack([.5+ang/2.35,.5+(v[:,2]-hc[2])/(2*c)*.98,np.zeros(len(v))],1)
        s.head=s.raw(v,fa,{"head":np.ones(len(v))},face_mat(),uv); s.headtop=V(0,0,hc[2]+c)
        s.scarf=s.hat=s.pom=None
        if scarf:
            tk,tl,tx=(.13,.30,.18) if kid else (.17,.5,.26)
            zc=p["neck"]-.03; rr=H[0]*.80
            ring=lambda q:((np.sqrt(((np.hypot(q[...,0],q[...,1]*1.15)-rr)/tk)**2+((q[...,2]-zc)/tk)**2))-1)*tk*.9
            tail=lambda q:rbox(q,V(tx,-H[1]-.13*tk/.17,zc-tl*.85),(tk*.94,.075*tk/.17,tl),.065*tk/.17)
            s.scarf=s.add(lambda q:smin(ring(q),tail(q),.06),(-1.1,-1.1,zc-1.1),(1.1,1.1,zc+.4),.032,{"chest":ring},scarf,.05)
        if hat:
            def hatf(q):
                p2=(q-hc)/np.array([1.075,1.075,1.14])+hc; dome=np.maximum(hf(p2),(hc[2]+c*.56)-q[...,2])
                rad=(np.abs(q[...,0]/a)**2.25+np.abs(q[...,1]/b)**2.25)**(1/2.25)*a; br=np.hypot(np.maximum(np.abs(rad-a*1.03),0)/.085,np.maximum(np.abs(q[...,2]-hc[2]-c*.60)-.07,0)/.085)*.085-.085
                return smin(dome,br,.03)
            s.hat=s.add(hatf,(-a*1.4,-b*1.4,hc[2]),(a*1.4,b*1.4,hc[2]+c*1.075+.4),.03,{"head":hatf},hat,.05)
            pf=lambda q:np.linalg.norm(q-hc-V(0,0,c*1.075+.17),axis=-1)-.24
            s.pom=s.add(pf,(-.3,-.3,hc[2]+c*1.075-.15),(.3,.3,hc[2]+c*1.075+.5),.03,{"head":pf},bpy.data.materials["pom"],.05)
    def add(s,f,lo,hi,res,parts,mt,tau,split=None):
        v,fa=mesh_sdf(f,lo,hi,res); ks=list(parts); D=np.stack([parts[k](v) for k in ks],1); D-=D.min(1,keepdims=True); W=np.exp(-D/tau); W/=W.sum(1,keepdims=True)
        W={k:W[:,i] for i,k in enumerate(ks)}
        kn=v.copy(); kn[:,0]=np.where(np.abs(np.zeros(len(v)))>0,0,np.arctan2(v[:,0],-v[:,1]*1.3)*.62); kn[:,1]=v[:,2]; kn[:,2]=v[:,2]
        sets=[kn]; lab=np.zeros(len(v),int)
        for k in ks:
            if k[:2]=="ua":
                m=s.rest[k]; l=(v-m[:3,3])@m[:3,:3]; q=kn.copy(); q[:,0]=np.arctan2(l[:,1],l[:,0])*.27; q[:,1]=-l[:,2]; q[:,2]=-9; sets.append(q); lab[(W[k]+W["fa"+k[2]])>.5]=len(sets)-1
        fl=lab[fa].max(1); kn=np.stack(sets)[fl[:,None],fa].reshape(-1,3)
        if split:
            a,b,z0,h=split; t=np.clip((v[:,2]-z0)/h+.5,0,1); w=W[a]; W[b]=w*(1-t); W[a]=w*t
        return s.raw(v,fa,W,mt,kn)
    def raw(s,v,fa,W,mt,kn):
        me=bpy.data.meshes.new(s.name); me.from_pydata(v.tolist(),[],fa.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(fa))
        at=me.attributes.new("kn","FLOAT_VECTOR","CORNER" if len(kn)==len(fa)*3 and len(kn)!=len(v) else "POINT"); at.data.foreach_set("vector",kn.astype(np.float32).ravel()); me.materials.append(mt)
        o=bpy.data.objects.new(s.name,me); bpy.context.collection.objects.link(o); s.parts.append((o,np.c_[v,np.ones(len(v))],W)); return o
    def solve(s,q):
        """q: root(x,y,z offs) yaw,pitch,roll | spine p,r,y | head p,r,y | hL,hR hand offset from shoulder in arm lengths (out,fwd,up) | fL,fR (out,fwd,up) ankle offs | curlL.."""
        p=s.P; G=q.get; G_={}; J={}; rest=G("rest")
        hz=p["hz"]; root=M(R('z',G("yaw",0)),V(0,0,0)); hip=root@M(np.eye(3),V(G("sx",0),G("sy",0),hz+G("up",0)))@M(R('z',G("hyaw",0))@R('y',G("hroll",0))@R('x',G("hpit",0)),V(0,0,0))
        G_["hips"]=hip@M(np.eye(3),V(0,0,-hz)); waist=V(0,0,p["tz"]-p["th_"][2]*.6-hz)
        ch=hip@M(np.eye(3),waist)@M(R('z',G("ty",0))@R('y',G("tr",0))@R('x',G("tp",0)),V(0,0,0)); G_["chest"]=ch@M(np.eye(3),-V(0,0,hz)-waist)
        tr=lambda m,v:(m@np.r_[v,1])[:3]
        nk=V(0,0,p["neck"]); G_["head"]=G_["chest"]@M(np.eye(3),nk)@M(R('z',G("ny",0))@R('y',G("nr",0))@R('x',G("np",0)),V(0,0,0))@M(np.eye(3),-nk)
        for sd,x in(("L",1),("R",-1)):
            # arms
            A=p["ua"]+p["fa"]; h=G("h"+sd,V(.80,.05,-.58) if rest else V(.45,.05,-.88)); cr=G_["chest"][:3,:3]; S0=V(x*p["sx"],0,p["sz"]); 
            lift=max(0,h[2])*.16*A; S=tr(G_["chest"],S0+V(0,-max(0,h[1])*.1*A,lift)); T=S+cr@(V(x*h[0],-h[1],h[2])*A)
            pole=cr@(V(x*.55,.8,-.55) if "e"+sd not in q else V(x*q["e"+sd][0],-q["e"+sd][1],q["e"+sd][2]))
            d=T-S; L=min(np.linalg.norm(d),A*.995); d=nz(d); T=S+d*L; c=(p["ua"]**2+L*L-p["fa"]**2)/(2*L); hh=math.sqrt(max(p["ua"]**2-c*c,0)); px=nz(pole-(pole@d)*d); E=S+d*c+px*hh
            G_["ua"+sd]=M(frame(E-S,px),S); G_["fa"+sd]=M(frame(T-E,px),E); tw=G("tw"+sd,0)*x
            F=frame(T-E,-px); G_["hn"+sd]=M(F,T)@M(R('z',tw)@R('x',0),V(0,0,0)); J["S"+sd],J["E"+sd],J["W"+sd]=S,E,T
            cu=G("c"+sd,.35); hnd=p["hand"]; sg=-x  # palm side
            for pre,cc in(("f",cu),("i",G("i"+sd,cu))):
                k=M(np.eye(3),V(0,0,hnd*.7))@M(R('x',sg*cc*1.5),V(0,0,0)); G_[pre+"k"+sd]=G_["hn"+sd]@k@M(np.eye(3),-V(0,0,hnd*.7))
                G_[pre+"e"+sd]=G_["hn"+sd]@k@M(np.eye(3),V(0,0,hnd*.34))@M(R('x',sg*cc*1.7),V(0,0,0))@M(np.eye(3),-V(0,0,hnd*1.04))
            # legs
            ll=p["th"]+p["sh"]; f=G("f"+sd,V(0,0,0)); Hp=tr(hip,V(x*p["hx"],0,0)); az=hz-ll
            At=tr(root,V(x*(p["hx"]+f[0]),-f[1],az*1.02+f[2])); d=At-Hp; L=min(np.linalg.norm(d),ll*.999); d=nz(d); At=Hp+d*L; c=(p["th"]**2+L*L-p["sh"]**2)/(2*L); hh=math.sqrt(max(p["th"]**2-c*c,0)); pl=hip[:3,:3]@V(x*.12,-1,0); px=nz(pl-(pl@d)*d); K=Hp+d*c+px*hh
            G_["th"+sd]=M(frame(K-Hp,px),Hp); G_["sh"+sd]=M(frame(At-K,px),K); J["H"+sd],J["K"+sd],J["A"+sd]=Hp,K,At
            G_["ft"+sd]=M(root[:3,:3]@R('x',G("a"+sd,0)),At)
        if rest: s.J=J
        return G_
    def pose(s,q,loc=(0,0,0)):
        g=s.solve(q); k=s.P["scale"]; A={b:g[b]@np.linalg.inv(s.rest[b]) for b in g}
        for o,v,W in s.parts:
            out=np.zeros((len(v),3))
            for b,w in W.items():
                i=w>1e-3; out[i]+=w[i,None]*(v[i]@A[b].T)[:,:3]
            out=out*k+np.array(loc); o.data.vertices.foreach_set("co",out.astype(np.float32).ravel()); o.data.update()
        t=s.head.data.materials[0].node_tree.nodes["FACE"]; t.image=s.faces[q.get("mouth","smile"),q.get("eyes","open")]
        return (A["head"]@np.r_[s.headtop,1])[:3]*k+np.array(loc)
# ---------- timing
def back(t,o=1.9): t-=1; return 1+(o+1)*t**3+o*t*t
def keys(t,ks,dur=.24):
    """pose-to-pose: fast move with overshoot, then hold. ks=[(time,dict)]"""
    cur=dict(ks[0][1])
    for (tk,k) in ks[1:]:
        if t<tk: break
        e=back(min(1,(t-tk)/dur)) 
        for n,v in k.items():
            if isinstance(v,str): cur[n]=v; continue
            a=cur.get(n,np.zeros_like(v) if isinstance(v,np.ndarray) else 0.); cur[n]=a+(v-a)*e
    return cur
def walk(ph,A,lift,bob,legz=1.):
    """bouncy blocky gait; ph in cycles. Lingers on contact, snaps through."""
    w=ph+.068*math.sin(4*math.pi*ph+2.75); q={}
    for sd,o in(("L",0),("R",.5)):
        u=(w+o)%1
        if u<.5: f=V(0,A*(1-4*u),0); a=-.35*max(0,1-u*10)
        else:
            k=(u-.5)*2; e=k*k*(3-2*k); f=V(0,A*(-1+2*e),lift*math.sin(math.pi*k)); a=.75*math.sin(math.pi*k)*(1-k)-.35*k**4
        q["f"+sd]=f; q["a"+sd]=a
    q["up"]=bob*(abs(math.sin(2*math.pi*w))-.55); q["hroll"]=.07*math.sin(2*math.pi*w); q["hyaw"]=.16*math.cos(2*math.pi*w); q["sx"]=.05*math.sin(2*math.pi*w)
    q["tr"]=-.11*math.sin(2*math.pi*w); q["ty"]=-.26*math.cos(2*math.pi*w); q["_w"]=w; return q
