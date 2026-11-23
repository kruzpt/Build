"""3MF de montagem visual V2 com todos os objetos inline e IDs únicos."""
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import xml.etree.ElementTree as ET
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / "source/duende-original-multicolor.3mf"
TARGET = ROOT / "downloads/mealheiro-caldeirao-duende-v2-MONTAGEM.3mf"
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
ET.register_namespace("", CORE)


def append_mesh_object(resources, object_id, stl_path, name):
    mesh = trimesh.load(stl_path, force="mesh")
    obj = ET.SubElement(resources, f"{{{CORE}}}object",
                        {"id": str(object_id), "type": "model", "name": name})
    xml_mesh = ET.SubElement(obj, f"{{{CORE}}}mesh")
    vertices = ET.SubElement(xml_mesh, f"{{{CORE}}}vertices")
    for x, y, z in mesh.vertices:
        ET.SubElement(vertices, f"{{{CORE}}}vertex",
                      {"x": f"{x:.6f}", "y": f"{y:.6f}", "z": f"{z:.6f}"})
    triangles = ET.SubElement(xml_mesh, f"{{{CORE}}}triangles")
    for a, b, c in mesh.faces:
        ET.SubElement(triangles, f"{{{CORE}}}triangle",
                      {"v1": str(a), "v2": str(b), "v3": str(c)})
    return mesh


with ZipFile(SOURCE) as archive:
    duende_xml = archive.read("3D/Objects/Object_1_1.model")
assert duende_xml.count(b"paint_color=") == 737854
duende_root = ET.fromstring(duende_xml)
duende_mesh = duende_root.find(f".//{{{CORE}}}mesh")
assert duende_mesh is not None

model = ET.Element(f"{{{CORE}}}model", {"unit": "millimeter", "xml:lang": "pt-PT"})
ET.SubElement(model, f"{{{CORE}}}metadata", {"name": "Title"}).text = "Mealheiro Caldeirao Duende V2 - montagem visual"
resources = ET.SubElement(model, f"{{{CORE}}}resources")
stats = {}
for object_id, filename, name in (
        (1, "caldeirao_corpo.stl", "Caldeirao preto"),
        (2, "caldeirao_ouro.stl", "Ouro integrado"),
        (3, "tampa_roscada.stl", "Tampa roscada")):
    mesh = append_mesh_object(resources, object_id, HERE / "stl" / filename, name)
    stats[name] = {"faces": len(mesh.faces), "watertight": mesh.is_watertight,
                   "bounds_mm": np.round(mesh.bounds, 2).tolist()}
duende_obj = ET.SubElement(resources, f"{{{CORE}}}object",
                           {"id": "4", "type": "model", "name": "Duende Meshy original"})
duende_obj.append(deepcopy(duende_mesh))

assembly = ET.SubElement(resources, f"{{{CORE}}}object",
                         {"id": "100", "type": "model", "name": "Montagem final visual"})
components = ET.SubElement(assembly, f"{{{CORE}}}components")
ET.SubElement(components, f"{{{CORE}}}component", {"objectid": "1"})
ET.SubElement(components, f"{{{CORE}}}component", {"objectid": "2"})
ET.SubElement(components, f"{{{CORE}}}component", {"objectid": "3"})
ET.SubElement(components, f"{{{CORE}}}component",
              {"objectid": "4", "transform": "1.15 0 0 0 1.15 0 0 0 1.15 -25 -55 108"})
build = ET.SubElement(model, f"{{{CORE}}}build")
ET.SubElement(build, f"{{{CORE}}}item", {"objectid": "100", "printable": "1"})
model_xml = ET.tostring(model, encoding="utf-8", xml_declaration=True)

settings = ET.Element("config")
settings_object = ET.SubElement(settings, "object", {"id": "100"})
ET.SubElement(settings_object, "metadata", {"key": "name", "value": "Mealheiro Caldeirao Duende V2 - montagem"})
for part_id, name, extruder in ((1, "Caldeirao preto", 2),
                                (2, "Ouro integrado", 3),
                                (3, "Tampa roscada", 2),
                                (4, "Duende pintado original", 1)):
    part = ET.SubElement(settings_object, "part", {"id": str(part_id), "subtype": "normal_part"})
    ET.SubElement(part, "metadata", {"key": "name", "value": name})
    ET.SubElement(part, "metadata", {"key": "extruder", "value": str(extruder)})
plate = ET.SubElement(settings, "plate")
instance = ET.SubElement(plate, "model_instance")
ET.SubElement(instance, "metadata", {"key": "object_id", "value": "100"})
ET.SubElement(instance, "metadata", {"key": "instance_id", "value": "0"})
settings_xml = ET.tostring(settings, encoding="utf-8", xml_declaration=True)

content_types = b'''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>'''
rels = b'''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>'''

TARGET.parent.mkdir(exist_ok=True)
with ZipFile(TARGET, "w", ZIP_DEFLATED) as archive:
    archive.writestr("[Content_Types].xml", content_types)
    archive.writestr("_rels/.rels", rels)
    archive.writestr("3D/3dmodel.model", model_xml)
    archive.writestr("Metadata/model_settings.config", settings_xml)
with ZipFile(TARGET) as archive:
    assert archive.testzip() is None
    parsed = ET.fromstring(archive.read("3D/3dmodel.model"))
    assert len(parsed.findall(f".//{{{CORE}}}build/{{{CORE}}}item")) == 1
    assert len(parsed.findall(f".//{{{CORE}}}object")) == 5
    assert archive.read("3D/3dmodel.model").count(b"paint_color=") == 737854

report = {
    "file": TARGET.name,
    "configuration": "visual assembly only",
    "build_items": 1,
    "unique_mesh_object_ids": [1, 2, 3, 4],
    "external_component_paths": 0,
    "duplicate_cauldron_instances": 0,
    "duende_painted_faces_preserved": 737854,
    "geometry_parts": stats,
    "snapmaker_orca_import_tested": False,
    "approved_for_final_engineering": False,
}
(HERE / "3mf-validation.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
