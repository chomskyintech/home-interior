"""
Home Interior — Blender scene generator
Run in Blender: Scripting workspace > Open > this file > Run Script.
Creates an editable two-room blockout and saves home_interior.blend beside this script.
All dimensions are metres; edit the CONFIG section before running.
"""
import bpy
import math
import os
from mathutils import Vector

# ---------------- CONFIG: placeholder dimensions; replace with measured values ----------------
DRAWING = {"name": "Drawing Room", "x": 0.0, "y": 0.0, "width": 6.0, "depth": 5.0}
DINING  = {"name": "Dining Room",  "x": 6.35, "y": 0.0, "width": 4.8, "depth": 4.2}
WALL_H = 3.1
WALL_T = 0.16
FLOOR_T = 0.12
# ---------------------------------------------------------------------------------------------

def mat(name, color, roughness=0.65, metallic=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    return m

ivory = mat("Warm ivory plaster", (0.78, 0.73, 0.64))
panel = mat("Panel moulding — ivory", (0.88, 0.84, 0.76))
walnut = mat("Dark walnut", (0.19, 0.105, 0.055))
wood = mat("Warm oak floor", (0.39, 0.24, 0.13))
sofa = mat("Sofa fabric — warm greige", (0.48, 0.43, 0.36))
cushion = mat("Cushion fabric — cream", (0.78, 0.72, 0.62))
rug = mat("Rug — sand", (0.66, 0.58, 0.46))
glass = mat("Window glass", (0.25, 0.42, 0.52), 0.22)
metal = mat("Brushed brass", (0.55, 0.36, 0.13), 0.3, 0.72)
white = mat("Ceiling white", (0.91, 0.89, 0.84))
dark = mat("Black details", (0.045, 0.04, 0.035), 0.3)

def cube(name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("Soft furniture edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return o

def cylinder(name, loc, radius, depth, material, vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    if material: o.data.materials.append(material)
    bevel = o.modifiers.new("Edge softness", "BEVEL")
    bevel.width = 0.025
    bevel.segments = 2
    return o

def room_shell(r):
    x, y, w, d = r["x"], r["y"], r["width"], r["depth"]
    cx, cy = x+w/2, y+d/2
    cube(r["name"]+" | floor", (cx,cy,-FLOOR_T/2), (w,d,FLOOR_T), wood, 0.025)
    # Three walls; front wall intentionally omitted for an open dollhouse view.
    cube(r["name"]+" | back wall", (cx,y+d-WALL_T/2,WALL_H/2), (w,WALL_T,WALL_H), ivory)
    cube(r["name"]+" | left wall", (x+WALL_T/2,cy,WALL_H/2), (WALL_T,d,WALL_H), ivory)
    cube(r["name"]+" | right wall", (x+w-WALL_T/2,cy,WALL_H/2), (WALL_T,d,WALL_H), ivory)
    # Skirting and cornice
    for xx in (x+WALL_T/2, x+w-WALL_T/2):
        cube("Skirting", (xx,cy,0.12), (WALL_T+0.02,d,0.18), panel, 0.015)
        cube("Ceiling cornice", (xx,cy,WALL_H-0.12), (WALL_T+0.04,d,0.16), panel, 0.02)
    cube("Back skirting", (cx,y+d-WALL_T/2,0.12), (w,WALL_T+0.02,0.18), panel, 0.015)
    cube("Back cornice", (cx,y+d-WALL_T/2,WALL_H-0.12), (w,WALL_T+0.04,0.16), panel, 0.02)
    # Ceiling slab is hidden in viewport by default but retained for editing.
    ceil = cube(r["name"]+" | ceiling (hidden)", (cx,cy,WALL_H+0.08), (w,d,0.16), white)
    ceil.hide_set(True)
    # Wall panel moulding on rear wall
    count = max(2, int(w/1.35))
    for i in range(count):
        px = x + (i+0.5)*w/count
        cube("Wall panel frame", (px,y+d-WALL_T-0.025,1.35), (w/count*0.72,0.055,1.45), panel, 0.025)
        cube("Wall panel inset", (px,y+d-WALL_T-0.055,1.35), (w/count*0.72-0.10,0.025,1.34), ivory, 0.015)
    return x,y,w,d,cx,cy

def window(r, center_x, z=1.95, width=2.1, height=1.45):
    y = r["y"] + r["depth"] - WALL_T - 0.045
    cube("Window | glass", (center_x,y,z), (width,height,0.045), glass)
    for dx in (-width/2,width/2):
        cube("Window | vertical frame", (center_x+dx,y-0.035,z), (0.075,height+0.12,0.10), panel, 0.015)
    for dz in (-height/2,height/2):
        cube("Window | horizontal frame", (center_x,y-0.035,z+dz), (width+0.12,0.075,0.10), panel, 0.015)
    cube("Window | centre mullion", (center_x,y-0.09,z), (0.045,height,0.06), panel, 0.01)
    cube("Window | sill", (center_x,y-0.11,z-height/2-0.07), (width+0.25,0.22,0.09), panel, 0.02)

def sofa_unit(name, loc, width=2.35, depth=0.9):
    x,y,z=loc
    cube(name+" | base",(x,y,z+0.28),(width,depth,0.42),sofa,0.12)
    cube(name+" | back",(x,y+depth*0.39,z+0.72),(width,0.22,0.82),sofa,0.10)
    for s in (-1,1):
        cube(name+" | arm",(x+s*(width/2-0.10),y,z+0.55),(0.20,depth,0.62),sofa,0.08)
    for i in range(3):
        px=x+(i-1)*width/3
        cube(name+" | seat cushion",(px,y-0.02,z+0.52),(width/3-0.035,depth*0.62,0.16),cushion,0.07)
        cube(name+" | back cushion",(px,y+depth*0.30,z+0.91),(width/3-0.06,0.16,0.48),cushion,0.07)

def chair(name, loc, material=walnut, seatmat=sofa):
    x,y,z=loc
    cube(name+" | seat",(x,y,z+0.48),(0.55,0.55,0.13),seatmat,0.045)
    cube(name+" | back",(x,y+0.23,z+0.88),(0.55,0.12,0.78),material,0.04)
    for dx in (-0.22,0.22):
        for dy in (-0.22,0.22):
            cube(name+" | leg",(x+dx,y+dy,z+0.23),(0.055,0.055,0.46),material,0.015)

def coffee_table(loc):
    x,y,z=loc
    cube("Coffee table | top",(x,y,z+0.42),(1.25,0.72,0.10),walnut,0.06)
    for dx in (-0.5,0.5):
        for dy in (-0.25,0.25):
            cube("Coffee table | leg",(x+dx,y+dy,z+0.20),(0.055,0.055,0.40),metal)

def dining_table(loc):
    x,y,z=loc
    cube("Dining table | top",(x,y,z+0.78),(2.1,1.05,0.13),walnut,0.06)
    for dx in (-0.85,0.85):
        for dy in (-0.38,0.38):
            cube("Dining table | leg",(x+dx,y+dy,z+0.38),(0.11,0.11,0.75),walnut,0.025)

def make_lamp(loc):
    x,y,z=loc
    cylinder("Floor lamp | base",(x,y,z+0.06),0.22,0.12,metal)
    cylinder("Floor lamp | stem",(x,y,z+0.88),0.025,1.55,metal)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.30, radius2=0.12, depth=0.32, location=(x,y,z+1.72))
    bpy.context.object.name="Floor lamp | shade"
    bpy.context.object.data.materials.append(cushion)

# Clear default scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Rooms and architectural features
dr = room_shell(DRAWING)
di = room_shell(DINING)
window(DRAWING, DRAWING["x"]+DRAWING["width"]*0.52, width=2.25, height=1.5)
window(DINING, DINING["x"]+DINING["width"]*0.52, width=1.8, height=1.35)

# Drawing room: rug, main sofa, accent seating, coffee table, console and lamp
x,y,w,d,cx,cy = dr
cube("Drawing room | area rug",(cx,y+2.05,0.015),(3.65,2.35,0.035),rug,0.035)
sofa_unit("Main sofa",(cx,y+3.45,0.0),2.65,0.88)
# two lounge chairs facing inward
chair("Accent chair left",(cx-1.45,y+1.55,0),walnut,sofa)
chair("Accent chair right",(cx+1.45,y+1.55,0),walnut,sofa)
coffee_table((cx,y+2.35,0))
cube("Console table | top",(cx,y+4.55,0.82),(2.2,0.38,0.12),walnut,0.04)
for dx in (-0.9,0.9):
    cube("Console table | leg",(cx+dx,y+4.55,0.40),(0.08,0.28,0.8),walnut)
make_lamp((x+0.55,y+0.65,0))

# Dining room: table, six chairs, rug and sideboard
x,y,w,d,cx,cy = di
cube("Dining room | area rug",(cx,y+2.05,0.015),(3.3,2.5,0.035),rug,0.03)
dining_table((cx,y+2.0,0))
for px in (-0.82,0.82):
    chair("Dining chair",(cx+px,y+1.20,0),walnut,cushion)
    chair("Dining chair",(cx+px,y+2.80,0),walnut,cushion)
for py in (1.72,2.28):
    chair("Dining chair",(cx-1.28,y+py,0),walnut,cushion)
cube("Dining sideboard | body",(cx,y+3.72,0.48),(2.3,0.48,0.88),walnut,0.035)
cube("Dining sideboard | top",(cx,y+3.72,0.96),(2.4,0.55,0.08),panel,0.025)

# Lighting
world = bpy.context.scene.world or bpy.data.worlds.new("Interior world")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.55,0.58,0.62,1)
world.node_tree.nodes["Background"].inputs[1].default_value=0.45
def area_light(name, loc, power, size, target):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=power
    data.shape="DISK"
    data.size=size
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location=loc
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
area_light("Large softbox — drawing", (3.0,2.0,6.5), 1150, 5.0, (3.0,2.5,0))
area_light("Large softbox — dining", (8.7,2.0,6.5), 950, 4.0, (8.7,2.0,0))

# Camera: open-front dollhouse angle
cam_data=bpy.data.cameras.new("Interior overview camera")
cam=bpy.data.objects.new("Interior overview camera",cam_data)
bpy.context.collection.objects.link(cam)
cam.location=(13.7,-12.5,10.5)
target=Vector((5.5,2.0,0.9))
cam.rotation_euler=(target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler()
cam_data.lens=38
scene=bpy.context.scene
scene.camera=cam
scene.render.engine="CYCLES"
scene.cycles.samples=32
scene.render.resolution_x=1600
scene.render.resolution_y=1000
scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"

# Set useful viewport framing and camera view
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective="CAMERA"

# Organize into collections by broad purpose
# Keep objects editable; descriptive object names are used instead of joined meshes.
scene.render.filepath="//home_interior_preview.png"
scene["project_note"]="Concept blockout based on user photos. Dimensions and openings are placeholders; replace with measured survey."
scene["drawing_room_dimensions_m"]=f'{DRAWING["width"]} x {DRAWING["depth"]}'
scene["dining_room_dimensions_m"]=f'{DINING["width"]} x {DINING["depth"]}'

# Save beside this script, or to the current Blender file directory when run from Text Editor.
try:
    base_dir=os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.getcwd()
    if not base_dir: base_dir=os.getcwd()
    output=os.path.join(base_dir,"home_interior.blend")
    bpy.ops.wm.save_as_mainfile(filepath=output)
    print("Saved Blender project:", output)
    bpy.ops.render.render(write_still=True)
except Exception as exc:
    print("Scene created, but save failed:", exc)
