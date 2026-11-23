"""Monta o caldeirão e preserva a pintura facial original do duende."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import xml.etree.ElementTree as ET
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / "source/duende-original-multicolor.3mf"
TARGET = ROOT / "downloads/mealheiro-caldeirao-duende-v1-Snapmaker-U1.3mf"
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PROD = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
ET.register_namespace("", CORE)
ET.register_namespace("p", PROD)


def mesh_model(stl_path, name):
    mesh = trimesh.load(stl_path, force="mesh")
    root = ET.Element(f"{{{CORE}}}model", {"unit": "millimeter", "xml:lang": "pt-PT"})
    resources = ET.SubElement(root, f"{{{CORE}}}resources")
    obj = ET.SubElement(resources, f"{{{CORE}}}object",
                        {"id": "1", "type": "model", "name": name})
    xml_mesh = ET.SubElement(obj, f"{{{CORE}}}mesh")
    vertices = ET.SubElement(xml_mesh, f"{{{CORE}}}vertices")
    for x, y, z in mesh.vertices:
        ET.SubElement(vertices, f"{{{CORE}}}vertex",
                      {"x": f"{x:.6f}", "y": f"{y:.6f}", "z": f"{z:.6f}"})
    triangles = ET.SubElement(xml_mesh, f"{{{CORE}}}triangles")
    for a, b, c in mesh.faces:
        ET.SubElement(triangles, f"{{{CORE}}}triangle",
                      {"v1": str(a), "v2": str(b), "v3": str(c)})
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), mesh


with ZipFile(SOURCE) as source_zip:
    duende_xml = source_zip.read("3D/Objects/Object_1_1.model")
assert duende_xml.count(b"paint_color=") == 737854

parts = (
    ("caldeirao", "caldeirao_corpo.stl", "Caldeirao preto", 2, None),
    ("ouro", "caldeirao_ouro.stl", "Ouro integrado", 3, None),
    ("tampa", "tampa_roscada.stl", "Tampa roscada preta", 2,
     "1 0 0 0 1 0 0 0 1 105 0 0"),
)
objects = {}
stats = {}
for key, filename, label, extruder, transform in parts:
    objects[key], mesh = mesh_model(HERE / "stl" / filename, label)
    stats[label] = {"faces": len(mesh.faces), "watertight": mesh.is_watertight,
                    "bounds_mm": np.round(mesh.bounds, 2).tolist(),
                    "extruder": extruder}

model = ET.Element(f"{{{CORE}}}model",
                   {"unit": "millimeter", "xml:lang": "pt-PT",
                    "requiredextensions": "p"})
ET.SubElement(model, f"{{{CORE}}}metadata", {"name": "Application"}).text = "Codex geometric 3MF"
ET.SubElement(model, f"{{{CORE}}}metadata", {"name": "Title"}).text = "Mealheiro Caldeirao com Duende V1"
resources = ET.SubElement(model, f"{{{CORE}}}resources")
assembly_id = 100
assembly = ET.SubElement(resources, f"{{{CORE}}}object",
                         {"id": str(assembly_id), "type": "model",
                          "name": "Mealheiro Caldeirao e Duende"})
components = ET.SubElement(assembly, f"{{{CORE}}}components")

component_specs = [
    ("caldeirao", 1, "3D/Objects/caldeirao.model", None),
    ("ouro", 1, "3D/Objects/ouro.model", None),
    ("tampa", 1, "3D/Objects/tampa.model", "1 0 0 0 1 0 0 0 1 105 0 0"),
    ("duende", 1, "3D/Objects/duende-original.model",
     "1.15 0 0 0 1.15 0 0 0 1.15 -25 -55 108"),
]
for _, object_id, path, transform in component_specs:
    attrs = {"objectid": str(object_id), f"{{{PROD}}}path": f"/{path}"}
    if transform:
        attrs["transform"] = transform
    ET.SubElement(components, f"{{{CORE}}}component", attrs)
build = ET.SubElement(model, f"{{{CORE}}}build")
ET.SubElement(build, f"{{{CORE}}}item",
              {"objectid": str(assembly_id),
               "transform": "1 0 0 0 1 0 0 0 1 120 135 0",
               "printable": "1"})
root_xml = ET.tostring(model, encoding="utf-8", xml_declaration=True)

settings = ET.Element("config")
settings_object = ET.SubElement(settings, "object", {"id": str(assembly_id)})
ET.SubElement(settings_object, "metadata", {"key": "name", "value": "Mealheiro Caldeirao Duende V1"})
setting_parts = [
    (1, "Caldeirao preto", 2), (2, "Ouro integrado", 3),
    (3, "Tampa roscada", 2), (4, "Duende Meshy pintado", 1),
]
for part_id, name, extruder in setting_parts:
    part = ET.SubElement(settings_object, "part", {"id": str(part_id), "subtype": "normal_part"})
    ET.SubElement(part, "metadata", {"key": "name", "value": name})
    ET.SubElement(part, "metadata", {"key": "extruder", "value": str(extruder)})
plate = ET.SubElement(settings, "plate")
ET.SubElement(plate, "metadata", {"key": "plater_id", "value": "1"})
instance = ET.SubElement(plate, "model_instance")
ET.SubElement(instance, "metadata", {"key": "object_id", "value": str(assembly_id)})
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
model_rels = b'''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/Objects/caldeirao.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
 <Relationship Target="/3D/Objects/ouro.model" Id="rel-2" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
 <Relationship Target="/3D/Objects/tampa.model" Id="rel-3" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
 <Relationship Target="/3D/Objects/duende-original.model" Id="rel-4" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>'''

TARGET.parent.mkdir(exist_ok=True)
with ZipFile(TARGET, "w", ZIP_DEFLATED) as archive:
    archive.writestr("[Content_Types].xml", content_types)
    archive.writestr("_rels/.rels", rels)
    archive.writestr("3D/3dmodel.model", root_xml)
    archive.writestr("3D/_rels/3dmodel.model.rels", model_rels)
    archive.writestr("3D/Objects/caldeirao.model", objects["caldeirao"])
    archive.writestr("3D/Objects/ouro.model", objects["ouro"])
    archive.writestr("3D/Objects/tampa.model", objects["tampa"])
    archive.writestr("3D/Objects/duende-original.model", duende_xml)
    archive.writestr("Metadata/model_settings.config", settings_xml)

with ZipFile(TARGET) as archive:
    assert archive.testzip() is None
    assert len(archive.namelist()) == 9
    assert archive.read("3D/Objects/duende-original.model").count(b"paint_color=") == 737854
report = {
    "file": TARGET.name,
    "unit": "millimeter",
    "assembly_parts": 4,
    "duende_painted_faces_preserved": 737854,
    "filament_mapping": {"green": 1, "black": 2, "skin_gold": 3, "orange": 4},
    "geometry_parts": stats,
    "snapmaker_u1_profile_included": False,
    "snapmaker_orca_import_tested": False,
    "thread_physical_tested": False,
}
(HERE / "3mf-validation.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
