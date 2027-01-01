import sys,os,random,time,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from rig import *
from mathutils import noise,Vector
W,S=int(sys.argv[1]),int(sys.argv[2]); sel=sys.argv[3]; OUT=sys.argv[4]; os.makedirs(OUT,exist_ok=True)
FPS=24; random.seed(4); rs=np.random.RandomState(3); sc=bpy.context.scene; C=bpy.context.collection
RED=mat("scarf",(.72,.015,.02),.8,19); MUS=mat("must",(.72,.015,.02),.8,19); POM=mat("pom",(.85,.85,.88),.9,30); PLUM=mat("plum",(.30,.035,.13),.75,18); TEAL=mat("teal",(.04,.36,.38),.75,21,(1.14,1.36,(.85,.85,.8))); WHITE=mat("wtop",SKIN,.55); NAVY=mat("navy",(.025,.04,.09),.75,18); CREAM=mat("cream",(.70,.60,.42),.75,21); ORANGE=mat("org",(.75,.16,.02),.6)
mom=Char("mom",ADULT,PLUM,mat("jeans",(.02,.032,.075),.8),mat("boot",(.12,.05,.022),.45),scarf=RED,hat=MUS)
kid=Char("kid",KID,TEAL,mat("kp",(.10,.12,.17),.8),mat("kb",(.82,.76,.66),.5),kid=True,scarf=RED,hat=MUS)
_ex={}
def extra(n):
    if n not in _ex:
        c=Char(n,ADULT,ORANGE,mat("rp",(.03,.03,.04),.8),mat("rb",(.02,.02,.02),.4),hat=mat("rh",(.02,.03,.06),.8,19) if n!="ghost" else None)
        if n=="ghost":
            g=bpy.data.materials.new("gh"); g.use_nodes=True; nt=g.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputMaterial"); m=nt.nodes.new("ShaderNodeMixShader"); e=nt.nodes.new("ShaderNodeEmission"); tr_=nt.nodes.new("ShaderNodeBsdfTransparent"); lw=nt.nodes.new("ShaderNodeLayerWeight"); ad=nt.nodes.new("ShaderNodeMath"); ad.operation="MULTIPLY_ADD"; ad.inputs[1].default_value=.6; ad.inputs[2].default_value=.13
            e.inputs[0].default_value=(.75,.87,1,1); e.inputs[1].default_value=1.5; nt.links.new(lw.outputs["Facing"],ad.inputs[0]); nt.links.new(ad.outputs[0],m.inputs[0]); nt.links.new(tr_.outputs[0],m.inputs[1]); nt.links.new(e.outputs[0],m.inputs[2]); nt.links.new(m.outputs[0],o.inputs[0])
            for ob,_,_ in c.parts: ob.data.materials[0]=g if ob is not c.head else ob.data.materials[0]
            hm=c.head.data.materials[0]; b=hm.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value=.55; b.inputs["Emission Color"].default_value=(.75,.87,1,1); b.inputs["Emission Strength"].default_value=.35
        _ex[n]=c
    return _ex[n]
GRP={}; CUR=['car']
# world
bpy.ops.mesh.primitive_grid_add(x_subdivisions=240,y_subdivisions=240,size=90); g=bpy.context.object
for v in g.data.vertices:
    p=v.co+Vector((0,32,0)); r=min(1,max(0,(abs(p.x)-2.3)/4)); v.co=p; v.co.z=noise.noise(p*.25)*1.3*r+r*.5+noise.noise(p*1.7)*.05-.03
g.data.polygons.foreach_set("use_smooth",[True]*len(g.data.polygons)); g.data.materials.append(mat("snow",(.42,.53,.78),.6))
pm=mat("pine",(.01,.03,.04),.9); sm=mat("psnow",(.6,.7,.9),.8); bpy.ops.object.select_all(action="DESELECT"); ps=[]
for i in range(6):
    bpy.ops.mesh.primitive_cone_add(vertices=11,radius1=1.7-.25*i,radius2=.12,depth=1.5,location=(0,0,1.3+i*.85),rotation=(0,0,i)); o=bpy.context.object; o.data.materials.append(pm); ps.append(o)
    bpy.ops.mesh.primitive_cone_add(vertices=11,radius1=1.15-.17*i,radius2=.1,depth=1.0,location=(.06,-.1,1.62+i*.85),rotation=(0,0,i+.3)); o=bpy.context.object; o.data.materials.append(sm); ps.append(o)
for o in ps:o.select_set(True)
bpy.ops.object.join(); tr=bpy.context.object; tr.location=(-7,14,0)
for i in range(190):
    o=tr.copy(); C.objects.link(o); x=random.uniform(-32,32); y=random.uniform(12,62)
    if abs(x)<6: x+=6.5*(1 if x>0 else -1)
    k=random.uniform(1,2.3); y=random.uniform(4,48); pz=noise.noise(Vector((x,y,0))*.25)*1.3+.45; o.location=(x,y,pz-.5+5.87*k*1.15); o.scale=(k,k,k*1.15); o.rotation_euler[2]=random.random()*6
def bx(c,h,r,mt):
    v,f=mesh_sdf(lambda q:rbox(q,V(*c),h,r),[c[i]-h[i]-.1 for i in range(3)],[c[i]+h[i]+.1 for i in range(3)],.07); me=bpy.data.meshes.new("b"); me.from_pydata(v.tolist(),[],f.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(f)); me.materials.append(mt); o=bpy.data.objects.new("b",me); C.objects.link(o); GRP.setdefault(CUR[0],[]).append(o)
bx((3.6,13,1.1),(1.7,3,.8),.3,mat("car",(.55,.13,.02),.3)); bx((3.6,13.3,2.3),(1.4,1.8,.7),.3,mat("gl",(.02,.03,.05),.1)); bx((3.6,13.3,3.05),(1.5,1.9,.22),.2,sm)
hl=mat("hl",(1,.72,.38),.5,em=45)
for s in(-1,1): bx((3.6+s*1.1,10,1.2),(.28,.08,.2),.08,hl)
# snowfall: one mesh
n=900; base=np.c_[rs.uniform(-7,7,n),rs.uniform(-5.2,16,n),rs.uniform(0,9,n)]; oc=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1.4],[0,0,-1.4]])*.022; of=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
me=bpy.data.meshes.new("fl"); me.from_pydata(np.zeros((n*6,3)).tolist(),[],(of[None]+np.arange(n)[:,None,None]*6).reshape(-1,3).tolist()); me.materials.append(mat("fl",(1,1,1),.9,em=.55)); flo=bpy.data.objects.new("fl",me); C.objects.link(flo); fsz=rs.uniform(.6,1.25,n)
def light(loc,e,col,size,aim):
    l=bpy.data.lights.new("l","AREA"); l.energy=e; l.color=col; l.size=size; o=bpy.data.objects.new("l",l); C.objects.link(o); return o
key=light(0,250,(.70,.82,1),3.,0); warm=light(0,1300,(1,.5,.16),1.4,0); rim=light(0,1500,(.30,.5,1),2.2,0)
def put(o,loc,aim): o.location=loc; o.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; tc=N("ShaderNodeTexCoord"); sp=N("ShaderNodeSeparateXYZ"); cr=N("ShaderNodeValToRGB"); no=N("ShaderNodeTexNoise"); mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.2,1.2,5); no.inputs["Scale"].default_value=2.2; no.inputs["Detail"].default_value=5
L(tc.outputs["Generated"],mp.inputs[0]); L(mp.outputs[0],no.inputs[0]); L(tc.outputs["Generated"],sp.inputs[0]); a=N("ShaderNodeMath"); a.operation="MULTIPLY_ADD"; L(no.outputs[0],a.inputs[0]); a.inputs[1].default_value=.42; L(sp.outputs["Z"],a.inputs[2]); L(a.outputs[0],cr.inputs[0]); e=cr.color_ramp.elements
e[0].position=.13; e[0].color=(.95,.30,.10,1); e[1].position=.78; e[1].color=(.008,.016,.06,1); x=e.new(.30); x.color=(.26,.10,.24,1); x=e.new(.5); x.color=(.03,.06,.19,1); L(cr.outputs[0],nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value=.85
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); C.objects.link(co); cam.sensor_fit="VERTICAL"; cam.sensor_height=36; sc.camera=co; cam.dof.use_dof=True
sc.render.resolution_x=W; sc.render.resolution_y=W*16//9; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.0
sc.render.engine="CYCLES"; c=sc.cycles; c.samples=S; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.adaptive_threshold=.06; sc.render.use_persistent_data=True; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=95
def shake(t,a): return V(math.sin(t*2.1)+.5*math.sin(t*5.3),0,math.sin(t*2.7+1)+.4*math.sin(t*6.1))*a
def shiver(q,t,a):
    for k,f in(("hL",71),("hR",83)): q[k]=q[k]+V(math.sin(t*f),math.sin(t*f*1.1+1),math.sin(t*f*.9))*a
    q["nr"]=q.get("nr",0)+math.sin(t*77)*a*.7; q["sx"]=q.get("sx",0)+math.sin(t*64)*a*.5; return q
blink=lambda t,ts:"shut" if any(x<=t<x+.11 for x in ts) else "open"
HUG=dict(hL=V(-.30,.50,-.42),hR=V(-.26,.58,-.30),eL=V(1,-.1,-.5),eR=V(1,-.1,-.5),cL=.5,cR=.5)

bpy.context.scene.cycles.transparent_max_bounces=6
CUR[0]="goal"
wood=mat("wood",(.10,.045,.02),.8); win=mat("win",(1,.55,.18),.5,em=9); redl=mat("redl",(1,.04,.02),.5,em=40)
bx((0,46,3),(5.5,3,3.2),.25,wood); bx((0,45.4,6.6),(6.3,4,.7),.6,sm); bx((0,42.9,1.9),(.9,.15,1.9),.1,win)
for s in(-3.2,3.2): bx((s,42.9,3.2),(1,.15,.9),.1,win)
bx((4.9,44,7),(.16,.16,6),.1,wood); bx((4.9,44,13.2),(.45,.45,.45),.3,redl)
CUR[0]="lan"; lanm=mat("lan",(1,.55,.18),.5,em=6); capm=mat("lcap",(.03,.03,.035),.4); LAN=[]
for (z,h,rr,mt) in((0,.13,.10,lanm),(.17,.035,.13,capm),(-.16,.035,.13,capm)):
    bpy.ops.mesh.primitive_cylinder_add(radius=rr,depth=h*2); o=bpy.context.object; o.data.materials.append(mt); LAN.append((o,V(0,0,z)))
_l=bpy.data.lights.new("p","POINT"); _l.energy=14; _l.color=(1,.55,.2); _l.shadow_soft_size=.15; o=bpy.data.objects.new("p",_l); C.objects.link(o); LAN.append((o,V(0,-.22,.1)))
USED={}
def P(ch,q,loc,hat=False,scarf=False,top=None):
    h=ch.pose(q,loc); USED[ch]=(hat,scarf); 
    if top: ch.top.data.materials[0]=top
    if hat: h=h+V(0,0,.25)
    return h
def lantern(ch,loc):
    k=ch.P["scale"]; c=(ch.J["WL"]+ch.J["WR"])/2*k+np.array(loc)+V(0,-.36,.14)
    for o,d in LAN: o.location=c+d; o.hide_render=False
CAMD=cam
exec(open(os.path.join(HERE,"shots.py")).read())
FR=[]; 
for i,(fn,du) in enumerate(SH):
    for f in range(round(du*FPS)): FR.append((i,f))
if __name__=="__main__":
    print("TOTAL",len(FR),len(FR)/FPS)
    if sel.startswith("part:"): k,n_=map(int,sel[5:].split("/")); todo=list(range(k,len(FR),n_))
    elif sel.startswith("shots:"):  # mid+late frame of chosen shots (or all)
        w_=sel[6:]; want=None if w_=="all" else set(map(int,w_.split(","))); todo=[]
        for i,(fn,du) in enumerate(SH):
            if want is None or i+1 in want: st=sum(round(d*FPS) for _,d in SH[:i]); m=round(du*FPS); todo+=[st+int(m*.22),st+int(m*.8)]
    elif sel.startswith("range:"): a_,b_,c_=map(int,sel[6:].split(",")); todo=list(range(a_,min(b_,len(FR)),c_))
    else: todo=[]
    from bpy_extras.object_utils import world_to_camera_view as w2c
    for g_ in todo:
        i,f=FR[g_]; t=f/FPS; t0=time.time(); fp=f"{OUT}/{g_:05d}.jpg"
        if os.path.exists(fp+".json"): continue
        USED.clear()
        for o,_ in LAN: o.hide_render=True
        r=dict(vis=(),mode="dusk",storm=1.,warm=1.,stop=2.); r.update(SH[i][0](t))
        for c_ in [mom,kid]+list(_ex.values()):
            for o,_,_ in c_.parts: o.hide_render=c_ not in USED
            if c_ in USED:
                for o,k in((c_.hat,0),(c_.pom,0),(c_.scarf,1)):
                    if o: o.hide_render=not USED[c_][k]
        for k in("car","goal"):
            for o in GRP[k]: o.hide_render=k not in r["vis"]
        loc,aim=V(*r["cam"]),V(*r["aim"]); lx,ly=r["at"]; co.location=loc; co.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); CAMD.lens=r["lens"]; CAMD.dof.focus_distance=r.get("foc",np.linalg.norm(aim-loc)); CAMD.dof.aperture_fstop=r["stop"]
        put(key,(lx-3.2,ly-4.5,5.2),(lx,ly,1.5)); put(warm,(lx+3.2,ly+3.4,2.4),(lx,ly,1.6)); put(rim,(lx-4,ly+3.5,5),(lx,ly,1.6)); warm.data.energy=1300*r["warm"]
        sp_=r["storm"]; b=base.copy(); T=g_/FPS; b[:,2]=(b[:,2]-T*(2.2+1.2*sp_))%9; b[:,0]=(b[:,0]+T*1.6*sp_+.15*np.sin(T*3+base[:,1]*9)+7)%14-7+lx; b[:,1]+=ly-2
        near=np.linalg.norm(b-loc,axis=1)<2.0; z=fsz.copy(); z[near]=0
        me.vertices.foreach_set("co",(b[:,None]+oc[None]*z[:,None,None]).astype(np.float32).ravel()); me.update(); bpy.context.view_layer.update()
        js=[]
        for h,n_,bt in r["heads"]: p=w2c(sc,co,Vector(h+V(0,0,.1))); js.append([p.x,1-p.y,p.z,n_,bt])
        sc.render.filepath=fp; bpy.ops.render.render(write_still=True); json.dump(dict(heads=js,mode=r["mode"],temp=r["temp"],title=r.get("title"),shot=i,t=t,wt=r.get("wt",0)),open(fp+".json","w")); print("F",g_,i+1,round(time.time()-t0,1),flush=True)
