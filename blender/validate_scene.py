"""Technical validation for the generated Blender interior project.

This validates file integrity, expected scene contents, cameras, and renderability.
It does NOT claim visual similarity to the reference photographs; that requires human review.
"""
import bpy
import os
import struct
import sys

scene = bpy.context.scene
errors = []

def require(condition, message):
    if not condition:
        errors.append(message)

require(len(bpy.data.objects) >= 100, f"Expected at least 100 editable objects; found {len(bpy.data.objects)}")
camera_names = {"Dining room camera", "Drawing room camera", "Two-room overview camera"}
available_cameras = {o.name for o in bpy.data.objects if o.type == "CAMERA"}
for name in camera_names:
    require(name in available_cameras, f"Missing camera: {name}")

required_names = [
    "Dining table | polished dark stone",
    "Dining console | body",
    "Main rear sofa upholstered plinth",
    "Right long sofa upholstered plinth",
    "Foreground sofa upholstered plinth",
    "Dining Room | back wall",
    "Drawing Room | back wall",
]
for name in required_names:
    require(name in bpy.data.objects, f"Missing expected scene object: {name}")

require(len(bpy.data.materials) >= 10, f"Expected at least 10 materials; found {len(bpy.data.materials)}")

# Re-opened .blend is already the active file. Render all named cameras at test resolution.
out = os.environ.get("BLENDER_TEST_OUTPUT", os.getcwd())
os.makedirs(out, exist_ok=True)
scene.render.resolution_x = 640
scene.render.resolution_y = 448
scene.render.resolution_percentage = 100
if scene.render.engine == "CYCLES":
    scene.cycles.samples = 8
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"

for camera_name, filename in [
    ("Dining room camera", "test_dining.png"),
    ("Drawing room camera", "test_drawing.png"),
    ("Two-room overview camera", "test_overview.png"),
]:
    camera = bpy.data.objects.get(camera_name)
    if camera and camera.type == "CAMERA":
        scene.camera = camera
        path = os.path.join(out, filename)
        scene.render.filepath = path
        try:
            bpy.ops.render.render(write_still=True)
            require(os.path.isfile(path), f"Render output missing: {filename}")
            if os.path.isfile(path):
                require(os.path.getsize(path) > 20000, f"Render output suspiciously small: {filename}")
                with open(path, "rb") as f:
                    header = f.read(24)
                require(header[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10]), f"Invalid PNG signature: {filename}")
                if len(header) == 24:
                    width, height = struct.unpack(">II", header[16:24])
                    require(width == 640 and height == 448, f"Unexpected dimensions for {filename}: {width}x{height}")
        except Exception as exc:
            errors.append(f"Render failed for {camera_name}: {exc}")

if errors:
    print("TECHNICAL VALIDATION FAILED:")
    for error in errors:
        print(" -", error)
    sys.exit(1)

print("TECHNICAL VALIDATION PASSED")
print(f"Objects: {len(bpy.data.objects)}; materials: {len(bpy.data.materials)}; cameras: {len(available_cameras)}")
print("All three cameras rendered valid 640x448 PNG test images.")
print("Visual similarity to reference photographs remains a separate manual review.")
