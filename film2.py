import sys,os,random,time,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from rig import *
from mathutils import noise,Vector
W,S=int(sys.argv[1]),int(sys.argv[2]); sel=sys.argv[3]; OUT=sys.argv[4]; os.makedirs(OUT,exist_ok=True)
FPS=24; random.seed(4); rs=np.random.RandomState(3); sc=bpy.context.scene; C=bpy.context.collection

POM=mat("pom",(.85,.85,.88),.9,30)
# striped sailor knit: reuse the band node, repeat it with a modulo
def stripes(n,col,bc,per,wid,knit):
    m=mat(n,col,.75,knit,(0.,1.,bc)); nt=m.node_tree; gt=[x for x in nt.nodes if x.type=="MATH" and x.operation=="GREATER_THAN"][0]; lt=[x for x in nt.nodes if x.type=="MATH" and x.operation=="LESS_THAN"][0]
    at=nt.nodes.new("ShaderNodeAttribute"); at.attribute_name="kn"; sp=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(at.outputs["Vector"],sp.inputs[0]); md=nt.nodes.new("ShaderNodeMath"); md.operation="FLOORED_MODULO" if 0 else "PINGPONG"; md.inputs[1].default_value=per; nt.links.new(sp.outputs[1],md.inputs[0])
    nt.links.new(md.outputs[0],gt.inputs[0]); nt.links.new(md.outputs[0],lt.inputs[0]); gt.inputs[1].default_value=per-wid; lt.inputs[1].default_value=9; return m
STR=stripes("sailor",(.72,.72,.70),(.02,.05,.17),.21,.085,18); YEL=mat("yel",(.86,.47,.02),.42); NAVY=mat("navy",(.025,.04,.09),.75,18); CREAM=mat("cream",(.70,.60,.42),.75,21); ORANGE=mat("org",(.80,.20,.02),.55)
dad=Char("dad",ADULT,STR,mat("jeans",(.05,.035,.02),.8),mat("boot",(.02,.018,.016),.4))
kid=Char("kid",KID,YEL,mat("kp",(.10,.12,.17),.8),mat("kb",(.70,.06,.04),.4),kid=True)
# folded paper hat
a_,b_,c_h=KID["hd"]; hz0=KID["neck"]+c_h*.93+c_h*.60
def paper(q):
    z=q[...,2]-hz0; ax_,ay=np.abs(q[...,0]),np.abs(q[...,1]); u=np.clip(z/1.0,0,1)
    X=ax_/(a_*1.17*np.clip(1-u,.03,1)); Y=ay/(b_*1.13*np.clip(1-u*1.02,.05,1)); tri=np.maximum(((X**2.3+Y**2.3)**(1/2.3)-1)*.30,np.maximum(-.05-z,z-.97))
    r2=(np.abs(q[...,0]/(a_*1.24))**2.3+np.abs(q[...,1]/(b_*1.20))**2.3)**(1/2.3); pk=.30*np.clip(ax_/a_-.55,0,1)
    return np.minimum(tri,np.maximum(np.abs(r2-1)*a_-.032,np.maximum(-.20-z,z-.20-pk)))
kid.hat=kid.add(paper,(-1.05,-1.,hz0-.25),(1.05,1.,hz0+1.05),.03,{"head":paper},mat("paper",(.80,.78,.70),.85),.05)
_ex={}
def extra(n):
    if n not in _ex:
        c=Char(n,ADULT,ORANGE,mat("rp",(.03,.03,.04),.8),mat("rb",(.02,.02,.02),.4),hat=mat("rh",(.02,.03,.06),.8,19) if n!="ghost" else None)
        if n=="ghost":
            g=bpy.data.materials.new("gh"); g.use_nodes=True; nt=g.node_tree; nt.nodes.clear(); N=nt.nodes.new; o=N("ShaderNodeOutputMaterial"); m=N("ShaderNodeMixShader"); e=N("ShaderNodeEmission"); tr_=N("ShaderNodeBsdfTransparent"); lw=N("ShaderNodeLayerWeight"); ad=N("ShaderNodeMath"); ad.operation="MULTIPLY_ADD"; ad.inputs[1].default_value=.55; ad.inputs[2].default_value=.16; fd=N("ShaderNodeMath"); fd.operation="MULTIPLY"; fd.name="FADE"; fd.inputs[1].default_value=1
            e.inputs[0].default_value=(.8,.92,1,1); e.inputs[1].default_value=1.9; L=nt.links.new; L(lw.outputs["Facing"],ad.inputs[0]); L(ad.outputs[0],fd.inputs[0]); L(fd.outputs[0],m.inputs[0]); L(tr_.outputs[0],m.inputs[1]); L(e.outputs[0],m.inputs[2]); L(m.outputs[0],o.inputs[0])
            for ob,_,_ in c.parts:
                if ob is not c.head: ob.data.materials[0]=g
            b=c.head.data.materials[0].node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value=.9; b.inputs["Emission Color"].default_value=(.75,.9,1,1); b.inputs["Emission Strength"].default_value=.5; c.gm=g; c.fm=b
        _ex[n]=c
    return _ex[n]
GRP={}; CUR=["town"]
def bx(c,h,r,mt):
    v,f=mesh_sdf(lambda q:rbox(q,V(*c),h,r),[c[i]-h[i]-.1 for i in range(3)],[c[i]+h[i]+.1 for i in range(3)],.07); me=bpy.data.meshes.new("b"); me.from_pydata(v.tolist(),[],f.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(f)); me.materials.append(mt); o=bpy.data.objects.new("b",me); C.objects.link(o); GRP.setdefault(CUR[0],[]).append(o)

def poly(vs,fs,mt,grp=None):
    me=bpy.data.meshes.new("m"); me.from_pydata([tuple(v) for v in vs],[],fs); me.materials.append(mt); me.update(); o=bpy.data.objects.new("m",me); C.objects.link(o); GRP.setdefault(grp or CUR[0],[]).append(o); return o
# ---- drowned town
wallm=[mat("w%d"%i,c,.8) for i,c in enumerate(((.20,.13,.10),(.12,.13,.16),(.24,.19,.13)))]; roofm=[mat("r%d"%i,c,.7) for i,c in enumerate(((.10,.03,.025),(.05,.05,.07),(.09,.055,.03)))]; lit=mat("lit",(1,.58,.2),.5,em=5); dk=mat("dkw",(.015,.02,.03),.2)
def house(x,y,w,d,h,rz,i):
    c,s_=math.cos(rz),math.sin(rz); T=lambda p:(x+p[0]*c-p[1]*s_,y+p[0]*s_+p[1]*c,p[2])
    poly([T(p) for p in((-w,-d,-2),(w,-d,-2),(w,d,-2),(-w,d,-2),(-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h),(0,-d,h+w*.85),(0,d,h+w*.85))],[(0,1,5,8,4),(2,3,7,9,6),(1,2,6,5),(3,0,4,7)],wallm[i%3])
    o_=.35; poly([T(p) for p in((-w-o_,-d-o_,h-o_*.85),(0,-d-o_,h+w*.85),(0,d+o_,h+w*.85),(-w-o_,d+o_,h-o_*.85),(w+o_,-d-o_,h-o_*.85),(w+o_,d+o_,h-o_*.85),(-w-o_,-d-o_,h-o_*.85+.22),(0,-d-o_,h+w*.85+.26),(0,d+o_,h+w*.85+.26),(-w-o_,d+o_,h-o_*.85+.22),(w+o_,-d-o_,h-o_*.85+.22),(w+o_,d+o_,h-o_*.85+.22))],[(0,1,7,6),(1,4,10,7),(3,2,8,9),(2,5,11,8),(6,7,8,9),(7,10,11,8),(0,6,9,3),(4,5,11,10)],roofm[i%3])
    for sx in(-.45,.45):
        for face,sy in((0,-d-.03),(1,d+.03)): poly([T((sx*w+a*.42,sy,h*.55+b*.5)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],lit if random.random()<.28 else dk)
for i in range(44):
    sd=1 if i%2 else -1; y=-26+i*2.35; house(sd*random.uniform(7.2,15),y,random.uniform(1.8,2.9),random.uniform(1.8,3),random.uniform(.5,2.2),random.uniform(-.35,.35),random.randrange(3))
pm=mat("tl",(.012,.016,.02),.9)
for i in range(150):
    a=random.uniform(0,2*pi_) if 0 else i/150*2*math.pi; R_=random.uniform(62,72); h=random.uniform(3,7.5); bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=3.2,radius2=.1,depth=h,location=(R_*math.cos(a),R_*math.sin(a)+14,h/2-.6)); o=bpy.context.object; o.data.materials.append(pm); GRP["town"].append(o)
lamp=mat("lamp",(1,.7,.35),.5,em=24)
for i in range(9):
    x=5.1*(1 if i%2 else -1); y=-14+i*7; til=random.uniform(-.12,.12)
    bpy.ops.mesh.primitive_cylinder_add(radius=.07,depth=6,location=(x,y,1.2),rotation=(til,til,0)); o=bpy.context.object; o.data.materials.append(pm); GRP["town"].append(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.24,location=(x+til*3,y-til*3,4.3)); o=bpy.context.object; o.data.materials.append(lamp if i%3 else pm); GRP["town"].append(o)
# ---- danger gauge board
im=Image.new("RGB",(360,1500),(235,232,222)); d_=ImageDraw.Draw(im); from PIL import ImageFont
f1=ImageFont.truetype(os.path.join(HERE,"bub.ttf"),150); f2=ImageFont.truetype(os.path.join(HERE,"bub.ttf"),74)
FT=200   # px per foot; 9 ft at the top
for k in range(7):
    y=1500-(k+1)*FT; n_=3+k; d_.rectangle([0,y,360,y+FT],fill=(190,18,16) if k%2 else (236,232,222)); d_.text((180,y+FT*.5),str(n_),font=f1,fill=(240,236,226) if k%2 else (190,18,16),anchor="mm"); d_.rectangle([0,y+FT-9,120,y+FT],fill=(20,20,20))
d_.rectangle([0,0,360,100],fill=(20,20,20)); d_.text((180,52),"DANGER",font=f2,fill=(250,205,40),anchor="mm")
for _ in range(260): x,y=random.randrange(360),random.randrange(1500); q=random.randrange(2,11); d_.ellipse([x,y,x+q,y+q*1.6],fill=random.choice([(92,52,30),(70,45,35),(150,120,90)]))
import tempfile; gp=os.path.join(tempfile.gettempdir(),"gauge%d.png"%os.getpid()); im.save(gp)
gm=mat("gauge",(1,1,1),.6); nt=gm.node_tree; ti=nt.nodes.new("ShaderNodeTexImage"); ti.image=bpy.data.images.load(gp); nt.links.new(ti.outputs[0],nt.nodes["Principled BSDF"].inputs["Base Color"])
me_=bpy.data.meshes.new("gb"); me_.from_pydata([(-.66,0,0),(.66,0,0),(.66,0,5.5),(-.66,0,5.5)],[],[(0,1,2,3)]); uv=me_.uv_layers.new(); 
for i,c_ in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c_
me_.materials.append(gm); GB=bpy.data.objects.new("gb",me_); C.objects.link(GB); CUR[0]="gauge"; bx((0,.16,2.6),(.16,.12,3.4),.04,mat("post",(.12,.07,.04),.8)); GP=GRP["gauge"][0]
def gauge(x,y,ft,rz=0.):   # water line (z=0) reads ft
    z=-(ft-3+.5)*FT/1500*5.5; GB.location=(x,y,z); GP.location=(x,y,z); GB.rotation_euler=GP.rotation_euler=(0,0,rz); SHOW.add("gauge")
# ---- red tub
def tubf(q):
    sd2=lambda h:rbox(np.stack([q[...,0],q[...,1],np.zeros_like(q[...,0])],-1),V(0,0,0),(h[0],h[1],5),.34)
    o=rbox(q,V(0,0,.27),(.82,1.10,.47),.24); i=rbox(q,V(0,0,.62),(.72,1.0,.70),.20); rim=np.hypot(sd2((.80,1.08)),q[...,2]-.72)-.075; return np.minimum(np.maximum(o,-i),rim)
v,f=mesh_sdf(tubf,(-1.05,-1.35,-.35),(1.05,1.35,.95),.035); me_=bpy.data.meshes.new("tub"); me_.from_pydata(v.tolist(),[],f.tolist()); me_.polygons.foreach_set("use_smooth",[True]*len(f)); me_.materials.append(mat("tub",(.74,.012,.012),.28)); TUB=bpy.data.objects.new("tub",me_); C.objects.link(TUB)
def ball(r,mt,sc_=(1,1,1),sub=2): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r); o=bpy.context.object; o.scale=sc_; o.data.materials.append(mt); bpy.ops.object.shade_smooth(); return o
holem=mat("hole",(.004,.004,.006),.9); HOLE=[]
for k in range(7): a=k/7*6.28; o=ball(.085,holem,(1,.75,1.5),1); o.parent=TUB; o.location=(.18+.055*math.cos(a),.42+.055*math.sin(a),-.14); HOLE.append(o)
for a in(.4,2.2,3.9): o=ball(.05,holem,(3.6,.25,2.5),1); o.parent=TUB; o.location=(.18+.17*math.cos(a),.42+.17*math.sin(a),-.14); o.rotation_euler[2]=a; HOLE.append(o)
tape=mat("tape",(.75,.75,.72),.6); PATCH=[]
for a in(.7,-.7): bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(.62,.13,.02); o.rotation_euler[2]=a; o.parent=TUB; o.location=(.18,.42,-.21); o.data.materials.append(tape); PATCH.append(o)
wd=mat("drop",(.55,.75,.85),.12); JET=[ball(.032,wd,(1,1,1.5),2) for _ in range(90)]
pud=poly([(.70*math.cos(a)*abs(math.cos(a))**-.3 if abs(math.cos(a))>1e-3 else 0,.97*math.sin(a),0) for a in np.linspace(0,6.283,40)[:-1]],[tuple(range(39))],mat("pud",(.05,.13,.16),.05),"pud")
# ---- water: fine near the tub, waves per frame
gx=np.sinh(np.linspace(-4.6,4.6,190))/np.sinh(4.6); gx=gx*78; GX,GY=np.meshgrid(gx,gx,indexing="ij"); nW=len(gx); idx=np.arange(nW*nW).reshape(nW,nW); wf=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
wme=bpy.data.meshes.new("water"); wme.from_pydata(np.stack([GX,GY,GX*0],-1).reshape(-1,3).tolist(),[],wf.tolist()); wme.polygons.foreach_set("use_smooth",[True]*len(wf)); WAT=bpy.data.objects.new("water",wme); C.objects.link(WAT)
wm=mat("waterm",(.018,.045,.055),.07); nt=wm.node_tree; N=nt.nodes.new; L=nt.links.new; tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping"); WMP=mp; no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=1.5; no.inputs["Detail"].default_value=4; bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.55; bp.inputs["Distance"].default_value=.12; L(tc.outputs["Object"],mp.inputs[0]); L(mp.outputs[0],no.inputs[0]); L(no.outputs[0],bp.inputs["Height"]); L(bp.outputs[0],nt.nodes["Principled BSDF"].inputs["Normal"])
sb=bpy.data.materials.new("surfbelow"); sb.use_nodes=True; nt=sb.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N("ShaderNodeOutputMaterial"); e=N("ShaderNodeEmission"); cr=N("ShaderNodeValToRGB"); vo=N("ShaderNodeTexVoronoi"); vo.feature="SMOOTH_F1"; vo.inputs["Scale"].default_value=.9; tc=N("ShaderNodeTexCoord"); SBM=N("ShaderNodeMapping"); L(tc.outputs["Object"],SBM.inputs[0]); L(SBM.outputs[0],vo.inputs[0]); L(vo.outputs[0],cr.inputs[0]); cd=N("ShaderNodeCameraData"); mr=N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=4; mr.inputs["From Max"].default_value=22; L(cd.outputs["View Distance"],mr.inputs[0]); mf=N("ShaderNodeMix"); mf.data_type="RGBA"; L(mr.outputs[0],mf.inputs["Factor"]); L(cr.outputs[0],mf.inputs["A"]); mf.inputs["B"].default_value=(.05,.22,.245,1); L(mf.outputs["Result"],e.inputs[0]); L(e.outputs[0],o.inputs[0]); cr.color_ramp.elements[0].color=(.10,.34,.36,1); cr.color_ramp.elements[0].position=.15; cr.color_ramp.elements[1].color=(.45,.85,.80,1); cr.color_ramp.elements[1].position=.85; e.inputs[1].default_value=.9
wme.materials.append(wm)
def waves(x,y,t): return .055*np.sin(x*.9+t*1.9)+.045*np.sin(y*1.1-t*2.3+x*.3)+.03*np.sin((x+y)*2.1+t*3.1)
# foam rings
fo=bpy.data.materials.new("foam"); fo.use_nodes=True; nt=fo.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(.75,.85,.88,1); b.inputs["Roughness"].default_value=.9; no=nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=5; cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.50; cr.color_ramp.elements[1].position=.62; cr.color_ramp.elements[1].color=(.8,.8,.8,1); nt.links.new(no.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs["Alpha"])
def ringmesh(): 
    n=72; vs=[(0,0,0)]*(n*2); fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; o=poly(vs,fs,fo,"foam"); return o
FOAM=[ringmesh() for _ in range(4)]; fk=[0]
def foam(x,y,a,b,t,w=.22,sq=2.):
    if fk[0]>=4: return
    o=FOAM[fk[0]]; fk[0]+=1; th=np.linspace(0,2*np.pi,73)[:-1]; c,s_=np.cos(th),np.sin(th); rr=(np.abs(c)**sq+np.abs(s_)**sq)**(-1/sq); wob=1+.05*np.sin(th*5+t*3)+.04*np.sin(th*9-t*4); out=[]
    for k in(0,1): ex=w*k*(1+.35*np.sin(th*4+t*2.2)); X=x+(a*wob+ex)*c*rr; Y=y+(b*wob+ex)*s_*rr; out.append(np.stack([X,Y,waves(X,Y,t)+.025],-1))
    o.data.vertices.foreach_set("co",np.concatenate(out).astype(np.float32).ravel()); o.data.update(); o.hide_render=False
# ---- sea bed (drowned road)
bed=bpy.data.materials.new("bed"); bed.use_nodes=True; nt=bed.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N("ShaderNodeOutputMaterial"); m=N("ShaderNodeMixShader"); df=N("ShaderNodeBsdfDiffuse"); em=N("ShaderNodeEmission"); BEDFOG=em; cd=N("ShaderNodeCameraData"); mr=N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=3; mr.inputs["From Max"].default_value=17; L(cd.outputs["View Distance"],mr.inputs[0]); L(mr.outputs[0],m.inputs[0]); L(df.outputs[0],m.inputs[1]); L(em.outputs[0],m.inputs[2]); L(m.outputs[0],o.inputs[0]); em.inputs[0].default_value=(.045,.20,.22,1)
tc=N("ShaderNodeTexCoord"); no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=3; no.inputs["Detail"].default_value=6; L(tc.outputs["Object"],no.inputs[0]); cr=N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(.03,.05,.05,1); cr.color_ramp.elements[1].color=(.16,.19,.17,1); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].position=.7; L(no.outputs[0],cr.inputs[0]); L(cr.outputs[0],df.inputs[0])
BED=poly([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],bed,"bed"); lane=mat("lane",(.55,.52,.36),.9)
for i in range(-6,7): BED2=poly([(-.11,i*2.6-.7,.012),(.11,i*2.6-.7,.012),(.11,i*2.6+.7,.012),(-.11,i*2.6+.7,.012)],[(0,1,2,3)],lane,"bed")
rock=mat("rock",(.09,.12,.12),.9)
for i in range(60): x=random.uniform(-8,8); x+=1.0*(1 if x>0 else -1); o=ball(random.uniform(.06,.3),rock,(1,1.2,.6),1); o.location=(x,random.uniform(-9,9),.02); GRP["bed"].append(o)
weed=mat("weed",(.03,.13,.07),.8); WEED=[]
for i in range(44):
    x=random.uniform(1.6,8)*random.choice((-1,1)); y=random.uniform(-6,9); h=random.uniform(.5,1.5); w_=.07; o=poly([(x-w_,y,0),(x+w_,y,0),(x+w_*.8,y,h*.5),(x-w_*.8,y,h*.5),(x,y,h)],[(0,1,2,3),(3,2,4)],weed,"bed"); WEED.append((o,x,y))
BED0=[(o,o.location.copy()) for o in GRP["bed"]]
# bubbles
BUB=[ball(.05,mat("bub",(.8,.95,.95),.1,em=.35),(1,1,1),2) for _ in range(26)]
# ---- rescue boat
CUR[0]="boat"; obm=mat("boatm",(.85,.22,.02),.4); wht=mat("bwht",(.8,.8,.8),.5)
v,f=mesh_sdf(lambda q:np.minimum(np.hypot(rbox(q*np.array([1,1,0]),V(0,0,0),(2.7,1.15,5),.9),q[...,2]-.45)-.36,rbox(q,V(0,0,.18),(2.6,1.05,.1),.05)),(-3.3,-1.7,-.1),(3.3,1.7,1.0),.06); me_=bpy.data.meshes.new("boat"); me_.from_pydata(v.tolist(),[],f.tolist()); me_.polygons.foreach_set("use_smooth",[True]*len(f)); me_.materials.append(obm); o=bpy.data.objects.new("boat",me_); o.location=(0,40.6,0); C.objects.link(o); GRP["boat"].append(o) if "boat" in GRP else GRP.setdefault("boat",[o])
bx((2.5,41,4.2),(.06,.06,4),.03,wht); o=ball(.30,mat("bl1",(1,.95,.8),.5,em=60)); o.location=(2.5,41,8.3); GRP["boat"].append(o); o=ball(.2,mat("bl2",(1,.05,.03),.5,em=40)); o.location=(-2.4,40.2,1.3); GRP["boat"].append(o)
# floating junk
CUR[0]="junk"; JK=[]
bx((0,0,0),(.5,.5,.42),.05,mat("crate",(.28,.15,.06),.8)); bx((0,0,0),(.95,.45,.07),.03,mat("door",(.14,.19,.17),.7)); JK=GRP["junk"]
duck=[ball(.26,mat("duck",(.95,.62,.03),.35),(1,1.25,.8)),ball(.17,bpy.data.materials["duck"]),ball(.07,mat("beak",(.9,.2,.02),.4),(1.1,1.3,.6))]
# ---- rain
n=620; base=np.c_[rs.uniform(-7,7,n),rs.uniform(-4.6,16,n),rs.uniform(0,9,n)]; oc=np.array([[.007,0,0],[-.007,0,0],[0,.007,0],[0,-.007,0],[.10,0,.34],[-.0,0,-.10]]); of=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
me=bpy.data.meshes.new("rain"); me.from_pydata(np.zeros((n*6,3)).tolist(),[],(of[None]+np.arange(n)[:,None,None]*6).reshape(-1,3).tolist()); me.materials.append(mat("rainm",(.6,.7,.85),.4,em=.28)); flo=bpy.data.objects.new("rain",me); C.objects.link(flo)
def light(loc,e,col,size,aim):
    l=bpy.data.lights.new("l","AREA"); l.energy=e; l.color=col; l.size=size; o=bpy.data.objects.new("l",l); C.objects.link(o); return o
key=light(0,270,(.70,.82,1),3.,0); warm=light(0,1300,(1,.5,.16),1.4,0); rim=light(0,1500,(.30,.5,1),2.2,0)
def put(o,loc,aim): o.location=loc; o.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat("-Z","Y").to_euler()

w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; tc=N("ShaderNodeTexCoord"); sp=N("ShaderNodeSeparateXYZ"); no=N("ShaderNodeTexNoise"); mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.3,1.3,5.5); no.inputs["Scale"].default_value=2.3; no.inputs["Detail"].default_value=6
L(tc.outputs["Generated"],mp.inputs[0]); L(mp.outputs[0],no.inputs[0]); L(tc.outputs["Generated"],sp.inputs[0]); a=N("ShaderNodeMath"); a.operation="MULTIPLY_ADD"; L(no.outputs[0],a.inputs[0]); a.inputs[1].default_value=.46; L(sp.outputs["Z"],a.inputs[2])
def ramp(cs):
    c=N("ShaderNodeValToRGB"); L(a.outputs[0],c.inputs[0]); e=c.color_ramp.elements; e[0].position,e[0].color=cs[0][0],(*cs[0][1],1); e[1].position,e[1].color=cs[-1][0],(*cs[-1][1],1)
    for p_,k in cs[1:-1]: x=e.new(p_); x.color=(*k,1)
    return c.outputs[0]
hot=ramp([(.15,(1.0,.20,.03)),(.27,(.62,.06,.035)),(.42,(.20,.035,.09)),(.60,(.075,.03,.10)),(.85,(.02,.014,.05))]); cold=ramp([(.15,(.30,.30,.42)),(.30,(.10,.15,.30)),(.5,(.04,.07,.17)),(.85,(.012,.02,.06))])
mr=N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=-.35; mr.inputs["From Max"].default_value=.35; L(sp.outputs["Y"],mr.inputs[0]); mx=N("ShaderNodeMix"); mx.data_type="RGBA"; L(mr.outputs[0],mx.inputs["Factor"]); HOTSWAP=(mx,hot,cold,nt)
L(cold,mx.inputs["A"]); L(hot,mx.inputs["B"]); mu=N("ShaderNodeMix"); mu.data_type="RGBA"; UNDER=mu.inputs["Factor"]; UNDER.default_value=0; L(mx.outputs["Result"],mu.inputs["A"]); mu.inputs["B"].default_value=(.045,.20,.22,1); L(mu.outputs["Result"],nt.nodes["Background"].inputs[0]); BGS=nt.nodes["Background"].inputs[1]; BGS.default_value=.9
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); C.objects.link(co); cam.sensor_fit="VERTICAL"; cam.sensor_height=36; sc.camera=co; cam.dof.use_dof=True
sc.render.resolution_x=W; sc.render.resolution_y=W*16//9; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.0
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=S; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.adaptive_threshold=.06; sc.render.use_persistent_data=True; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=95
def shake(t,a): return V(math.sin(t*2.1)+.5*math.sin(t*5.3),0,math.sin(t*2.7+1)+.4*math.sin(t*6.1))*a
def shiver(q,t,a):
    for k,f in(("hL",71),("hR",83)): q[k]=q[k]+V(math.sin(t*f),math.sin(t*f*1.1+1),math.sin(t*f*.9))*a
    q["nr"]=q.get("nr",0)+math.sin(t*77)*a*.7; q["sx"]=q.get("sx",0)+math.sin(t*64)*a*.5; return q
blink=lambda t,ts:"shut" if any(x<=t<x+.11 for x in ts) else "open"

sc.cycles.transparent_max_bounces=8; CAMD=cam; USED={}; SHOW=set(); TB={}
def P(ch,q,loc,hat=False,top=None):
    h=ch.pose(q,loc); USED[ch]=(hat,)
    if top: ch.top.data.materials[0]=top
    return h+V(0,0,.62 if ch is kid and hat else (.25 if hat else 0))
def reach(ch,q,loc,sd,tgt,curl=.15):
    """put the wrist of arm sd on a world point"""
    k=ch.P["scale"]; A=ch.P["ua"]+ch.P["fa"]; x=1 if sd=="L" else -1; g=ch.solve(q); d=g["chest"][:3,:3].T@((np.array(tgt)-np.array(loc))/k-ch.J["S"+sd]); q["h"+sd]=V(x*d[0],-d[1],d[2])/A; q["c"+sd]=curl; return q
def tub(x,y,t,yaw=0.,hole=0,patch=0,lift=0.):
    z=waves(np.array(x),np.array(y),t)*.9+lift; TUB.location=(x,y,z); TUB.rotation_euler=(.035*math.sin(t*2.2),.05*math.sin(t*1.7+1),yaw); TUB.hide_render=False; TB.update(x=x,y=y,yaw=yaw,z=float(z))
    for o in HOLE:o.hide_render=not hole
    for o in PATCH:o.hide_render=not patch
    return float(z)
exec(open(os.path.join(HERE,"shots2.py")).read())
FR=[(i,f) for i,(fn,du) in enumerate(SH) for f in range(round(du*FPS))]
if __name__=="__main__":
    print("TOTAL",len(FR),len(FR)/FPS,len(SH))
    if sel.startswith("part:"): k,n_=map(int,sel[5:].split("/")); todo=list(range(k,len(FR),n_))
    elif sel.startswith("shots:"):
        w_=sel[6:]; want=None if w_=="all" else set(map(int,w_.split(","))); todo=[]
        for i,(fn,du) in enumerate(SH):
            if want is None or i+1 in want: st=sum(round(d*FPS) for _,d in SH[:i]); m=round(du*FPS); todo+=[st+int(m*.25),st+int(m*.8)]
    elif sel.startswith("range:"): a_,b_,c_=map(int,sel[6:].split(",")); todo=list(range(a_,min(b_,len(FR)),c_))
    else: todo=[]
    from bpy_extras.object_utils import world_to_camera_view as w2c
    for g_ in todo:
        i,f=FR[g_]; t=f/FPS; T=g_/FPS; t0=time.time(); fp=f"{OUT}/{g_:05d}.jpg"
        if os.path.exists(fp+".json"): continue
        USED.clear(); SHOW.clear(); TB.clear(); fk[0]=0
        for o in [TUB,GB]+HOLE+PATCH+JET+BUB+FOAM+duck+GRP["junk"]+GRP["pud"]: o.hide_render=True
        r=dict(vis=("town",),mode="dusk",storm=1.,warm=1.,stop=2.8,depth=3.1,flash=0.); r.update(SH[i][0](t)); und=r["mode"] in("under","nunder"); night=r["mode"] in("night","nunder")
        for c_ in [dad,kid]+list(_ex.values()):
            for o,_,_ in c_.parts: o.hide_render=c_ not in USED
            if c_ in USED and c_.hat: c_.hat.hide_render=not USED[c_][0]
            if c_ in USED and c_.pom: c_.pom.hide_render=True
        for k in("town","boat","bed"):
            on=(k=="bed") if und else (k in r["vis"])
            for o in GRP[k]: o.hide_render=not on
        GP.hide_render=GB.hide_render="gauge" not in SHOW
        loc,aim=V(*r["cam"]),V(*r["aim"]); lx,ly=r["at"]; co.location=loc; co.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); CAMD.lens=r["lens"]; CAMD.dof.focus_distance=r.get("foc",np.linalg.norm(aim-loc)); CAMD.dof.aperture_fstop=r["stop"]
        if und:
            for o,l0 in BED0: o.location=l0+Vector((0,ly*0,-r["depth"]+.07))
            put(key,(lx-1.5,ly-2.6,1.2),(lx,ly,-3.2)); key.data.energy=520; key.data.color=(.55,1,.95); put(rim,(lx+2,ly+3.5,1.),(lx,ly,-3)); rim.data.energy=1500; rim.data.color=(.3,.95,.9); put(warm,tuple(loc+V(.6,0,-.5)),tuple(aim)); warm.data.energy=r.get('fill',150); warm.data.color=(.6,1,.95)
        else:
            put(key,(lx-3.2,ly-4.5,4.4),(lx,ly,.9)); put(warm,(lx+3.4,ly+3.4,2.2),(lx,ly,.9)); put(rim,(lx-4,ly+3.5,4.4),(lx,ly,.9)); key.data.energy=270; key.data.color=(.72,.82,1); rim.data.energy=1300; rim.data.color=(.45,.5,1); warm.data.energy=1500*r["warm"]; warm.data.color=(1,.34,.10)
        if r.get("back"): # camera looks toward -y: light from the other side
            put(key,(lx+3.2,ly+4.5,4.4),(lx,ly,.9)); put(warm,(lx-3.4,ly-3.4,2.2),(lx,ly,.9)); put(rim,(lx+4,ly-3.5,4.4),(lx,ly,.9))
        if und:
            for o,x_,y_ in WEED: o.hide_render=math.hypot(x_-loc[0],y_-loc[1])<3.4
        UNDER.default_value=1. if und else 0.; BGS.default_value=(1.5 if und else .9)*(1+3*r["flash"]); key.data.energy*=1+4*r["flash"]
        WMP.inputs["Location"].default_value=(T*.25,T*.35,T*.45); SBM.inputs["Location"].default_value=(T*.3,T*.2,T*.5)
        cx,cy=(TB["x"],TB["y"]) if TB else (lx,ly); X=GX+cx; Y=GY+cy; Z=waves(X,Y,T if 0 else t)*(.35 if night else 1.)
        if TB:
            c_,s_=math.cos(TB["yaw"]),math.sin(TB["yaw"]); u=GX*c_+GY*s_; v_=-GX*s_+GY*c_; ins=(np.abs(u)<.76)&(np.abs(v_)<1.03)&((np.abs(u)<.60)|(np.abs(v_)<.88)); Z=np.where(ins,-.6 if not und else .55,Z)
        wme.materials[0]=sb if und else wm; wme.vertices.foreach_set("co",np.stack([X,Y,Z],-1).astype(np.float32).ravel()); wme.update()
        flo.hide_render=und or r["storm"]<=0; sp_=r["storm"]; b=base.copy(); b[:,2]=(b[:,2]-T*13)%9; b[:,0]=(b[:,0]-T*3.4+7)%14-7+lx; b[:,1]=b[:,1]*(-1 if r.get("back") else 1)+ly
        near=(np.linalg.norm(b-loc,axis=1)<1.7)|(np.arange(n)>n*sp_); z=np.where(near,0.,1.)
        me.vertices.foreach_set("co",(b[:,None]+oc[None]*z[:,None,None]).astype(np.float32).ravel()); me.update(); bpy.context.view_layer.update()
        js=[]
        for h,n_,bt in r["heads"]: p=w2c(sc,co,Vector(h+V(0,0,.1))); js.append([p.x,1-p.y,p.z,n_,bt])
        sc.render.filepath=fp; bpy.ops.render.render(write_still=True); json.dump(dict(heads=js,mode=r["mode"],temp=r["temp"],title=r.get("title"),shot=i,t=t),open(fp+".json","w")); print("F",g_,i+1,round(time.time()-t0,1),flush=True)
