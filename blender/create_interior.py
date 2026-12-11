"""Photo-referenced editable interior model. Dimensions are visual estimates/placeholders."""
import bpy, math, os
from mathutils import Vector

# Approximate footprints only; measure the real rooms before construction.
DRAW = dict(name="Drawing Room", x=0.0, y=0.0, w=6.0, d=5.0)
DIN  = dict(name="Dining Room", x=6.35, y=0.0, w=4.8, d=4.2)
H=3.05
# ---------- materials ----------
def material(name, color, rough=.55, metallic=0, noise=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metallic
    if noise:
        n=m.node_tree.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=145; n.inputs["Detail"].default_value=2
        b=m.node_tree.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.16; b.inputs["Distance"].default_value=.025
        m.node_tree.links.new(n.outputs["Fac"],b.inputs["Height"]); m.node_tree.links.new(b.outputs["Normal"],p.inputs["Normal"])
    return m
wall=material("Warm greige textured wallpaper",(.57,.53,.47),.92,noise=1)
ivory=material("Ivory ceiling and moulding",(.88,.85,.78))
cream=material("Champagne upholstery",(.48,.44,.39),.88,noise=1)
lightcream=material("Pale ivory upholstery",(.70,.66,.60),.9,noise=1)
darkwood=material("Deep espresso stained wood",(.075,.043,.026),.28)
walnut=material("Warm walnut",(.22,.12,.065),.3)
tile=material("Large charcoal porcelain tile",(.055,.048,.042),.32)
gold=material("Antique brushed brass",(.58,.36,.12),.25,.78)
black=material("Matte black metal",(.025,.024,.022),.28,.35)
glass=material("Window glass",(.23,.36,.42),.12)
curtain=material("Taupe satin curtain",(.48,.42,.35),.75,noise=1)
sheer=material("Sheer voile",(.86,.82,.74),.8)
marble=material("Dark polished marble",(.105,.085,.07),.18)
rugmat=material("Traditional beige rug",(.48,.40,.31),.95,noise=1)
art1=material("Artwork muted ochre",(.32,.19,.10),.6)
def cube(n,loc,dim,ma,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=n; o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if ma:o.data.materials.append(ma)
    if bev:
        m=o.modifiers.new("Rounded edges","BEVEL");m.width=bev;m.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def uv(n,loc,scale,ma):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=loc)
    o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(ma)
    bpy.ops.object.shade_smooth();return o
def cyl(n,loc,r,depth,ma,vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=loc)
    o=bpy.context.object;o.name=n;o.data.materials.append(ma)
    b=o.modifiers.new("Soft edges","BEVEL");b.width=.018;b.segments=2
    return o
def curve(n,pts,bevel,ma,cyclic=False):
    c=bpy.data.curves.new(n,"CURVE");c.dimensions="3D";c.bevel_depth=bevel;c.bevel_resolution=3
    s=c.splines.new("POLY");s.points.add(len(pts)-1)
    for p,co in zip(s.points,pts):p.co=(*co,1)
    s.use_cyclic_u=cyclic;o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.data.materials.append(ma);return o
def ring(n,center,radius,z,ma,thick=.025):
    pts=[(center[0]+radius*math.cos(i*2*math.pi/96),center[1]+radius*math.sin(i*2*math.pi/96),z) for i in range(96)]
    return curve(n,pts,thick,ma,True)
def fabric_sofa(n,x,y,z,w,depth,ma=cream):
    # Layered rounded upholstery rather than a stack of sharp rectangular blocks.
    cube(n+" upholstered base",(x,y,z+.25),(w,depth,.34),ma,.16)
    cube(n+" seat deck",(x,y-.045,z+.43),(w-.16,depth*.72,.20),lightcream,.095)
    cube(n+" back body",(x,y+depth*.34,z+.72),(w,.22,.72),ma,.16)
    count=max(2,round(w/.72))
    for i in range(count):
        xx=x+(i-(count-1)/2)*(w/count)
        cube(n+" loose seat cushion",(xx,y-.09,z+.54),(w/count-.045,depth*.58,.19),lightcream,.085)
        pad=cube(n+" loose back cushion",(xx,y+depth*.235,z+.82),(w/count-.055,.19,.49),lightcream,.095)
        pad.rotation_euler[1]=(-1 if i%2 else 1)*.025
    for s in (-1,1):
        cube(n+" rounded arm",(x+s*(w/2-.13),y,z+.58),(.28,depth,.60),ma,.13)
        cube(n+" arm top pad",(x+s*(w/2-.13),y-.015,z+.88),(.25,depth*.82,.12),lightcream,.055)
    for xx in (-w*.34,w*.34):
        for yy in (-depth*.34,depth*.30): cube(n+" tapered walnut foot",(x+xx,y+yy,z+.105),(.085,.085,.21),darkwood,.025)
def armchair(n,x,y,z,ma=cream):
    cube(n+" seat",(x,y,z+.48),(.73,.70,.18),lightcream,.09)
    cube(n+" upholstered back",(x,y+.27,z+.91),(.74,.18,.88),ma,.13)
    for s in (-1,1):
        cube(n+" curved arm",(x+s*.34,y,z+.68),(.14,.68,.22),darkwood,.06)
        cube(n+" arm pad",(x+s*.34,y,z+.79),(.15,.62,.12),ma,.055)
        for yy in (-.25,.25):cube(n+" leg",(x+s*.29,y+yy,z+.22),(.065,.065,.44),darkwood,.02)
def table_round(x,y,z,r=.62):
    cyl("Coffee table walnut top",(x,y,z+.48),r,.12,darkwood)
    cyl("Coffee table brass pedestal",(x,y,z+.24),.10,.42,gold)
    for a in (0,2.094,4.188):
        cube("Coffee table splayed foot",(x+.34*math.cos(a),y+.34*math.sin(a),z+.09),(.36,.07,.07),gold,.025)
def dining_chair(x,y,z,rot=0):
    # Transform every chair component together so the back faces away from the table.
    def tr(px,py):
        dx,dy=px-x,py-y
        return (x+dx*math.cos(rot)-dy*math.sin(rot),y+dx*math.sin(rot)+dy*math.cos(rot))
    def part(name,px,py,pz,dim,ma,bev):
        ox,oy=tr(px,py)
        o=cube(name,(ox,oy,pz),dim,ma,bev);o.rotation_euler[2]=rot
        return o
    part("Dining chair | upholstered seat",x,y,z+.49,(.58,.57,.16),cream,.09)
    part("Dining chair | padded curved back",x,y+.235,z+.91,(.59,.16,.76),lightcream,.12)
    # Dark walnut side rails and gently arched top rail.
    for sx in (-1,1):
        part("Dining chair | walnut side frame",x+sx*.29,y+.22,z+.88,(.075,.10,.88),darkwood,.035)
        for yy in (-.22,.22):
            part("Dining chair | tapered leg",x+sx*.23,y+yy,z+.23,(.065,.065,.46),darkwood,.025)
    pts=[]
    for i in range(25):
        a=math.pi*i/24
        px=x+.30*math.cos(a); py=y+.22+.10*math.sin(a)
        qx,qy=tr(px,py);pts.append((qx,qy,z+1.30))
    curve("Dining chair | curved walnut crest",pts,.035,darkwood)
def curtain_wall_back(cx,y,z0,width,height):
    # Repeated folded fabric strips with a softly curved profile.
    for side in (-1,1):
        x0=cx+side*(width*.30)
        for i in range(11):
            xx=x0+side*i*.055
            o=cube("Drapery | pleated panel",(xx,y,z0+height/2),(.085,.13,height),curtain,.035)
            o.rotation_euler[1]=side*.025
        cube("Drapery | tieback",(cx+side*width*.40,y-.09,z0+height*.48),(.48,.07,.07),gold,.025)
    cube("Sheer curtain",(cx,y+.03,z0+height/2),(width*.70,.035,height),sheer,.01)
def window_back(cx,y,z,width,height):
    cube("Window | dark glass",(cx,y,z),(width,height,.045),glass)
    for xx in (-width/2,width/2):
        cube("Window | jamb",(cx+xx,y-.055,z),(.075,height+.12,.11),ivory,.015)
    for zz in (-height/2,height/2):
        cube("Window | lintel",(cx,y-.055,z+zz),(width+.12,.075,.11),ivory,.015)
    for i in range(1,5):
        xx=cx-width/2+width*i/5
        cube("Window | mullion",(xx,y-.10,z),(.035,height,.06),ivory,.01)
    cube("Window | sill",(cx,y-.12,z-height/2-.07),(width+.24,.22,.10),ivory,.02)
def panel_wall_back(r, openings=()):
    x,y,w,d=r["x"],r["y"],r["w"],r["d"]; by=y+d-.10
    # wall panels, intentionally individually editable
    count=5 if w>5 else 4
    for i in range(count):
        px=x+(i+.5)*w/count
        cube("Wall moulding | panel outer",(px,by-.035,1.55),(w/count*.78,.055,1.72),ivory,.025)
        cube("Wall moulding | panel inset",(px,by-.069,1.55),(w/count*.78-.10,.025,1.55),wall,.018)
    cube("Wall moulding | dado rail",(x+w/2,by-.08,1.0),(w,.10,.055),ivory,.018)
def room(r,window_mode="back"):
    x,y,w,d=r["x"],r["y"],r["w"],r["d"];cx=x+w/2;cy=y+d/2
    cube(r["name"]+" | tiled floor",(cx,cy,-.08),(w,d,.16),tile,.025)
    # tile grid joints
    for xx in [x+i*.6 for i in range(1,int(w/.6))]:
        cube("Floor tile grout",(xx,cy,.004),(.009,d,.008),black)
    for yy in [y+i*.6 for i in range(1,int(d/.6))]:
        cube("Floor tile grout",(cx,yy,.004),(w,.009,.008),black)
    cube(r["name"]+" | back wall",(cx,y+d-.09,H/2),(w,.18,H),wall)
    cube(r["name"]+" | left wall",(x+.09,cy,H/2),(.18,d,H),wall)
    cube(r["name"]+" | right wall",(x+w-.09,cy,H/2),(.18,d,H),wall)
    # skirting and cornices
    for xx in (x+.09,x+w-.09):
        cube("Skirting",(xx,cy,.12),(.20,d,.20),ivory,.025)
        cube("Crown moulding",(xx,cy,H-.12),(.24,d,.18),ivory,.035)
    cube("Back skirting",(cx,y+d-.09,.12),(w,.20,.20),ivory,.025)
    cube("Back crown moulding",(cx,y+d-.09,H-.12),(w,.24,.18),ivory,.035)
    # recessed tray ceiling with dark reveal and perimeter cove
    cube(r["name"]+" | ceiling slab",(cx,cy,H+.02),(w,d,.12),ivory)
    cube("Ceiling tray | inset",(cx,cy,H-.015),(w-1.0,d-1.0,.055),wall,.025)
    cube("Ceiling tray | dark perimeter",(cx,cy,H-.045),(w-.72,d-.72,.035),black,.015)
    cube("Ceiling tray | inner ivory reveal",(cx,cy,H-.065),(w-.82,d-.82,.025),ivory,.01)
    panel_wall_back(r)
    return cx,cy
def door_back(x,y,z=1.08):
    cube("Dark timber door",(x,y,z),(.98,.13,2.16),darkwood,.035)
    for dz in (-.55,.05,.55):
        cube("Door recessed panel",(x,y-.075,z+dz),(.62,.035,.40),walnut,.035)
    cube("Door handle",(x-.36,y-.12,z),(.045,.045,.22),gold,.015)
def chandelier(cx,cy,z,style="ring"):
    cyl("Chandelier ceiling canopy",(cx,cy,z+.02),.15,.06,gold)
    for dx in (-.18,.18):cyl("Chandelier suspension",(cx+dx,cy,z-.36),.012,.72,gold,16)
    ring("Chandelier sculptural ring",(cx,cy),.48,z-.75,black if style=="loops" else gold,.035)
    if style=="loops":
        for i in range(7):
            xx=cx+(i-3)*.19
            pts=[]
            for j in range(32):
                a=2*math.pi*j/31
                pts.append((xx+.13*math.cos(a),cy+.13*math.sin(a),z-.80+.28*math.sin(a)))
            curve("Chandelier | black oval loop",pts,.025,black,True)
    else:
        ring("Chandelier inner ring",(cx,cy),.43,z-.83,gold,.03)
    for i in range(8):
        a=i*math.tau/8; px=cx+.66*math.cos(a);py=cy+.66*math.sin(a)
        curve("Chandelier arm",[(cx,cy,z-.78),(px,py,z-.95),(px,py,z-1.08)],.018,gold)
        uv("Chandelier bulb",(px,py,z-1.12),(.075,.075,.10),ivory)
def ac_unit(x,y,z):
    cube("Wall mounted split AC",(x,y,z),(1.15,.28,.30),ivory,.09)
    cube("AC lower vent",(x,y-.15,z-.09),(.92,.035,.045),black,.012)
def fan(cx,cy,z):
    cyl("Ceiling fan motor",(cx,cy,z),.13,.18,black)
    for i in range(3):
        a=i*math.tau/3
        blade=cube("Ceiling fan | blade",(cx+.60*math.cos(a),cy+.60*math.sin(a),z-.04),(.95,.16,.035),black,.07)
        blade.rotation_euler[2]=a
def wall_art(x,y,z,ma=art1):
    cube("Framed artwork | frame",(x,y,z),(.86,.08,1.05),gold,.025)
    cube("Framed artwork | canvas",(x,y-.05,z),(.74,.025,.93),ma,.01)
    uv("Artwork abstract motif",(x,y-.075,z),(.20,.025,.28),gold)

# ---------- assemble dining room ----------
dcx,dcy=room(DIN)
dx,dy=DIN["x"],DIN["y"]
# dining room window is on the left wall, matching photo viewpoint
wx=dx+.10
cube("Dining window | glazing",(wx,dy+2.15,1.85),(.045,2.05,1.72),glass)
for yy in (dy+1.10,dy+3.20):cube("Dining window | side frame",(wx-.06,yy,1.85),(.10,.075,1.85),ivory,.015)
for zz in (1.0,2.70):cube("Dining window | top bottom frame",(wx-.06,dy+2.15,zz),(.10,2.18,.075),ivory,.015)
for i in range(1,5):cube("Dining window | mullion",(wx-.10,dy+1.10+i*.42,1.85),(.05,.035,1.65),ivory)
# curtains along left wall
for side in (-1,1):
    for i in range(9):
        yy=dy+2.15+side*(.82+i*.055)
        cube("Dining curtain | pleat",(dx+.31,yy,1.88),(.16,.075,1.95),curtain,.035)
cube("Dining curtain | pelmet",(dx+.30,dy+2.15,2.88),(.18,2.35,.12),ivory,.025)
# dark door on rear wall, right-hand position
door_back(dx+3.75,dy+DIN["d"]-.18,1.12)
# table top, polished stone, walnut apron and base
tx,ty=dcx,dy+2.12
cube("Dining table | walnut apron",(tx,ty,.72),(2.65,1.20,.22),darkwood,.07)
cube("Dining table | polished dark stone",(tx,ty,.86),(2.82,1.34,.12),marble,.065)
for sx in (-1,1):
    for sy in (-1,1):cube("Dining table | carved leg",(tx+sx*1.05,ty+sy*.43,.37),(.16,.16,.70),darkwood,.035)
# 8 chairs, three along each long side plus one at each end
for side in (-1,1):
    for i in (-1,0,1): dining_chair(tx+i*.82,ty+side*.91,0,math.pi if side<0 else 0)
dining_chair(tx-1.72,ty,0,math.pi/2); dining_chair(tx+1.72,ty,0,-math.pi/2)
# sideboard and flowers arrangement on back wall
cube("Dining console | body",(dcx,dy+DIN["d"]-.43,.55),(2.05,.42,.95),darkwood,.045)
cube("Dining console | brass top",(dcx,dy+DIN["d"]-.43,1.05),(2.15,.48,.07),gold,.02)
for i in range(4):
    x=dcx+(i-1.5)*.42
    cyl("Vase",(x,dy+DIN["d"]-.35,1.25),.12,.34,gold)
    for j in range(4):
        curve("Flower stem",[(x,dy+DIN["d"]-.35,1.38),(x+(j-1.5)*.10,dy+DIN["d"]-.35,1.70)],.009,walnut)
        uv("Flower bloom",(x+(j-1.5)*.10,dy+DIN["d"]-.35,1.72),(.09,.09,.10),lightcream)
# The reference pendant is a compact black open-loop sculpture, not a chandelier canopy.
for i in range(5):
    xx=dcx+(i-2)*.16
    pts=[]
    for j in range(40):
        a=2*math.pi*j/39
        pts.append((xx+.10*math.cos(a),dy+2.0+.10*math.sin(a),H-.62+.17*math.sin(a)))
    curve("Dining pendant | black loop",pts,.022,black,True)
cyl("Dining pendant | small canopy",(dcx,dy+2.0,H-.02),.075,.045,black)
# AC on wall above the window
ac_unit(dx+.55,dy+2.15,2.78)

# ---------- assemble drawing room ----------
lcx,lcy=room(DRAW)
lx,ly=DRAW["x"],DRAW["y"]
window_back(lcx,ly+DRAW["d"]-.20,2.0,2.65,1.55)
curtain_wall_back(lcx,ly+DRAW["d"]-.36,.62,3.75,2.15)
ac_unit(lx+1.0,ly+DRAW["d"]-.35,2.78)
# central sofa faces the camera; second sofa on right side
fabric_sofa("Main rear sofa",lcx,ly+3.60,0,2.15,.88)
fabric_sofa("Right long sofa",lx+4.82,ly+2.25,0,2.65,.90)
# rotate right sofa to run along room depth
for o in bpy.context.scene.objects:
    if o.name.startswith("Right long sofa"):
        # Rotate each component around the sofa centre, not around its own origin.
        px, py = lx+4.82, ly+2.25
        ox, oy = o.location.x, o.location.y
        o.location.x = px - (oy-py)
        o.location.y = py + (ox-px)
        o.rotation_euler[2] += math.pi/2
# foreground sofa back toward camera
fabric_sofa("Foreground sofa",lcx,ly+.62,0,2.85,.88)
armchair("Left accent chair one",lx+.85,ly+2.15,0)
armchair("Left accent chair two",lx+1.10,ly+1.35,0)
# area rugs, table and side tables
cube("Living room | patterned area rug",(lcx,ly+2.25,.018),(4.25,2.75,.035),rugmat,.025)
table_round(lcx,ly+2.22,0,.68)
for sx in (-1,1):
    cube("End table",(lcx+sx*2.45,ly+2.2,.48),(.62,.62,.10),darkwood,.045)
    cyl("End table brass base",(lcx+sx*2.45,ly+2.2,.24),.07,.40,gold)
# framed art on left wall and right wall
wall_art(lx+.22,ly+3.0,1.85)
wall_art(lx+.22,ly+4.0,1.85)
# Ceiling fixtures from reference: chandelier plus two dark fans
chandelier(lcx,ly+2.65,H,"ring")
fan(lx+1.65,ly+2.5,H-.12);fan(lx+4.45,ly+2.5,H-.12)

# lighting
world=bpy.data.worlds.new("Warm interior ambient");world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.55,.49,.40,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.35
bpy.context.scene.world=world
def area(name,loc,target,power,size):
    d=bpy.data.lights.new(name,"AREA");d.energy=power;d.shape="DISK";d.size=size
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
area("Dining soft window light",(dx+1,dy+1.4,2.55),(dcx,dy+2,0),170,3.2)
area("Dining warm ceiling fill",(dcx,dy+2,H-.25),(dcx,dy+2,0),95,2.8)
area("Living window daylight",(lcx,ly+1.2,2.8),(lcx,ly+3,0),190,3.4)
area("Living warm ceiling fill",(lcx,ly+2.6,H-.2),(lcx,ly+2.6,0),110,2.8)
# render settings
scene=bpy.context.scene;scene.render.engine="CYCLES";scene.cycles.samples=192;scene.cycles.use_denoising=True
scene.render.resolution_x=1100;scene.render.resolution_y=770;scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX";scene.view_settings.look="AgX - Medium High Contrast";scene.view_settings.exposure=-0.65
scene.render.image_settings.file_format="PNG"
scene.render.film_transparent=False
scene["project_note"]="Detailed editable visual model based on user photographs. Footprints and positions are approximate; not a measured survey."
scene["drawing_room_dimensions"]="6.0 x 5.0 m (placeholder)"
scene["dining_room_dimensions"]="4.8 x 4.2 m (placeholder)"
# Two independent room cameras, each saved as a separate photorealistic preview.
def camera(name,loc,target,lens=40):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o)
    o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler();d.lens=lens;return o
out=os.getcwd()
cam_d=camera("Dining room camera",(dcx-2.15,dy-3.15,3.25),(dcx,dy+2.10,.92),34)
scene.camera=cam_d;scene.render.filepath=os.path.join(out,"dining_room_preview.png");bpy.ops.render.render(write_still=True)
cam_l=camera("Drawing room camera",(lcx-.25,ly-2.45,2.75),(lcx,ly+2.55,1.28),34)
scene.camera=cam_l;scene.render.filepath=os.path.join(out,"drawing_room_preview.png");bpy.ops.render.render(write_still=True)
# overview camera retained as active camera
overview=camera("Two-room overview camera",(8.5,-4.0,8.0),(5.6,2.0,1.0),38);scene.camera=overview
scene.render.filepath=os.path.join(out,"home_interior_preview.png")
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,"home_interior.blend"))
print("Created editable two-room model and three previews in",out)
