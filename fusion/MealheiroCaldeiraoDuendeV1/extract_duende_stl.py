"""Extrai o mesh original do duende para STL sem alterar a geometria."""
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source/duende-original-multicolor.3mf"
TARGET = HERE / "stl/duende-original.stl"
NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}

with ZipFile(SOURCE) as archive:
    root = ET.fromstring(archive.read("3D/Objects/Object_1_1.model"))
vertices = np.asarray([[float(v.get(axis)) for axis in ("x", "y", "z")]
                       for v in root.findall(".//m:vertex", NS)])
faces = np.asarray([[int(t.get(index)) for index in ("v1", "v2", "v3")]
                    for t in root.findall(".//m:triangle", NS)])
mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
mesh.export(TARGET)
print(TARGET)
