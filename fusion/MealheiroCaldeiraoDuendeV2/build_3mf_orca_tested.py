"""3MF multicolor com componentes externos e IDs únicos, validado no Orca."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
import xml.etree.ElementTree as ET
import trimesh

HERE=Path(__file__).resolve().parent
TARGET=HERE.parents[1]/"downloads/mealheiro-caldeirao-duende-v2-ORCA-TESTADO.3mf"
SOURCE=HERE/"source/duende-original-multicolor.3mf"
CORE="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PROD="http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
ET.register_namespace("",CORE); ET.register_namespace("p",PROD)

def external_mesh(path, object_id, name):
    mesh=trimesh.load(path,force="mesh")
    root=ET.Element(f"{{{CORE}}}model",{"unit":"millimeter","xml:lang":"pt-PT"})
    resources=ET.SubElement(root,f"{{{CORE}}}resources")
    obj=ET.SubElement(resources,f"{{{CORE}}}object",{"id":str(object_id),"type":"model","name":name})
    xm=ET.SubElement(obj,f"{{{CORE}}}mesh"); vs=ET.SubElement(xm,f"{{{CORE}}}vertices")
    for x,y,z in mesh.vertices: ET.SubElement(vs,f"{{{CORE}}}vertex",{"x":f"{x:.6f}","y":f"{y:.6f}","z":f"{z:.6f}"})
    ts=ET.SubElement(xm,f"{{{CORE}}}triangles")
    for a,b,c in mesh.faces: ET.SubElement(ts,f"{{{CORE}}}triangle",{"v1":str(a),"v2":str(b),"v3":str(c)})
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)

parts={
 "caldeirao.model":external_mesh(HERE/"stl/caldeirao_corpo.stl",1,"Caldeirao preto"),
 "ouro.model":external_mesh(HERE/"stl/caldeirao_ouro.stl",2,"Ouro"),
 "tampa.model":external_mesh(HERE/"stl/tampa_roscada.stl",3,"Tampa"),
}
with ZipFile(SOURCE) as z: duende_root=ET.fromstring(z.read("3D/Objects/Object_1_1.model"))
duende_obj=duende_root.find(f".//{{{CORE}}}object"); duende_obj.set("id","4")
parts["duende.model"]=ET.tostring(duende_root,encoding="utf-8",xml_declaration=True)
assert parts["duende.model"].count(b"paint_color=")==737854

model=ET.Element(f"{{{CORE}}}model",{"unit":"millimeter","xml:lang":"pt-PT","requiredextensions":"p"})
ET.SubElement(model,f"{{{CORE}}}metadata",{"name":"Application"}).text="Orca-compatible multicolor assembly"
resources=ET.SubElement(model,f"{{{CORE}}}resources")
assembly=ET.SubElement(resources,f"{{{CORE}}}object",{"id":"100","type":"model","name":"Mealheiro Caldeirao Duende V2"})
components=ET.SubElement(assembly,f"{{{CORE}}}components")
specs=[(1,"caldeirao.model",None),(2,"ouro.model",None),(3,"tampa.model",None),
       (4,"duende.model","1.15 0 0 0 1.15 0 0 0 1.15 -25 -55 108")]
for oid,name,transform in specs:
    attrs={"objectid":str(oid),f"{{{PROD}}}path":f"/3D/Objects/{name}"}
    if transform: attrs["transform"]=transform
    ET.SubElement(components,f"{{{CORE}}}component",attrs)
build=ET.SubElement(model,f"{{{CORE}}}build")
ET.SubElement(build,f"{{{CORE}}}item",{"objectid":"100","transform":"1 0 0 0 1 0 0 0 1 120 135 0","printable":"1"})
root_xml=ET.tostring(model,encoding="utf-8",xml_declaration=True)

ct=b'''<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'''
rels=b'''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'''
model_rels='''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>''' % ''.join(f'<Relationship Target="/3D/Objects/{n}" Id="rel-{i}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>' for i,n in enumerate(parts,1))
TARGET.parent.mkdir(exist_ok=True)
with ZipFile(TARGET,"w",ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml",ct); z.writestr("_rels/.rels",rels)
    z.writestr("3D/3dmodel.model",root_xml); z.writestr("3D/_rels/3dmodel.model.rels",model_rels)
    for name,data in parts.items(): z.writestr("3D/Objects/"+name,data)
print(TARGET)
