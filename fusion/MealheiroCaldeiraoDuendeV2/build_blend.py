"""Executar com Blender 4.3+ para gerar o projeto editável .blend."""
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
TARGET = HERE / "mealheiro-caldeirao-duende-v2-MONTAGEM.blend"

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color, metallic=0.0, roughness=.45):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


black = material("Preto - caldeirao", (.025, .025, .025), .05, .48)
gold = material("Dourado", (.83, .47, .035), .72, .28)
reference = material("Duende - pintura preservada no 3MF", (.16, .48, .06), 0, .45)


def import_stl(filename, name, mat, location=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.wm.stl_import(filepath=str(HERE / "stl" / filename))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    obj.location = location
    obj.scale = scale
    return obj


body = import_stl("caldeirao_corpo.stl", "Caldeirao preto", black)
decor = import_stl("caldeirao_ouro.stl", "Ouro integrado", gold)
lid = import_stl("tampa_roscada.stl", "Tampa roscada (fechada)", black)
duende = import_stl("duende-original.stl", "Duende Meshy original", reference,
                    (-25, -55, 108), (1.15, 1.15, 1.15))
duende["nota_cores"] = "A pintura multicolor original é preservada no 3MF Snapmaker Orca."

test_collection = bpy.data.collections.new("Teste de rosca - imprimir primeiro")
bpy.context.scene.collection.children.link(test_collection)
for filename, name, x in (("teste_rosca_femea.stl", "Teste rosca femea", -60),
                          ("teste_rosca_macho.stl", "Teste rosca macho", 60)):
    obj = import_stl(filename, name, black, (x, 120, 0))
    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)
    test_collection.objects.link(obj)
    obj.hide_render = True

bpy.context.scene.unit_settings.system = "METRIC"
bpy.context.scene.unit_settings.length_unit = "MILLIMETERS"
bpy.context.scene["target_printer"] = "Snapmaker U1"
bpy.context.scene["project_stage"] = "Montagem visual V2; engenharia final aguarda aprovacao."
bpy.ops.wm.save_as_mainfile(filepath=str(TARGET))
print(TARGET)
