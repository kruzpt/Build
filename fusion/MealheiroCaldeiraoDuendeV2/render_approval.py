"""Renderiza cinco vistas reais da montagem visual V2 no Blender."""
from pathlib import Path
import math
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
BLEND = HERE / "mealheiro-caldeirao-duende-v2-MONTAGEM.blend"
OUT = HERE.parents[1] / "designs"
OUT.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 900
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = 1.7
scene.world.color = (0.12, 0.12, 0.12)

# Chao neutro para leitura da silhueta.
bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, -9))
floor = bpy.context.object
floor.name = "Chao de apresentacao"
mat = bpy.data.materials.new("Chao quente")
mat.diffuse_color = (0.14, 0.11, 0.085, 1)
floor.data.materials.append(mat)

def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def add_area(name, location, energy, size):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.shape, data.size = energy, 'DISK', size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    point_at(obj, (0, 0, 65))

add_area("Key", (-120, -150, 210), 1800, 100)
add_area("Fill", (130, -80, 150), 1300, 90)
add_area("Rim", (20, 150, 190), 1500, 80)

data = bpy.data.cameras.new("Camera aprovacao")
camera = bpy.data.objects.new("Camera aprovacao", data)
scene.collection.objects.link(camera)
scene.camera = camera
data.lens = 58

duende = bpy.data.objects.get("Duende Meshy original")
lid = bpy.data.objects.get("Tampa roscada (fechada)")

views = {
    "frente": ((0, -285, 100), (0, -5, 65)),
    "lateral": ((255, -95, 105), (0, -5, 65)),
    "topo": ((0, -70, 300), (0, -5, 72)),
    "inferior": ((175, -205, -115), (0, 0, 28)),
}
for label, (location, target) in views.items():
    camera.location = location
    point_at(camera, target)
    scene.render.filepath = str(OUT / f"mealheiro-duende-v2-{label}.png")
    bpy.ops.render.render(write_still=True)

# Vista explodida: deslocamentos temporarios, mantendo a montagem guardada intacta.
original_duende = duende.location.copy()
original_lid = lid.location.copy()
duende.location.x -= 95
duende.location.z += 25
lid.location.z -= 48
camera.location = (245, -310, 180)
point_at(camera, (0, 0, 58))
scene.render.filepath = str(OUT / "mealheiro-duende-v2-explodida.png")
bpy.ops.render.render(write_still=True)
duende.location = original_duende
lid.location = original_lid
print("\n".join(str(OUT / f"mealheiro-duende-v2-{v}.png") for v in (*views, "explodida")))
