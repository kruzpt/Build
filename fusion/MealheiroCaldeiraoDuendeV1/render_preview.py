"""Prancha de validação da geometria real do caldeirão e tampa."""
from pathlib import Path
import sys
import numpy as np
import trimesh
import manifold3d as md
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "fusion/tools"))
from generate_universo_stand import render_meshes


def item(name, color, move=(0, 0, 0)):
    tri = trimesh.load(HERE / "stl" / f"{name}.stl", force="mesh")
    mesh = md.Mesh(np.asarray(tri.vertices, dtype=np.float32),
                   np.asarray(tri.faces, dtype=np.uint32))
    return md.Manifold(mesh).translate(move), color


pot = [item("caldeirao_corpo", "#202020"), item("caldeirao_ouro", "#D9A21B")]
exploded = [*pot, item("tampa_roscada", "#303030", (0, 0, -22))]
views = (
    ("FRENTE", pot, (0, -1, .16)),
    ("PERSPETIVA", pot, (.65, -.75, .28)),
    ("TRASEIRA", pot, (0, 1, .16)),
    ("TAMPA INFERIOR", exploded, (.6, -.7, -.35)),
)
font = ImageFont.load_default(size=22)
canvas = Image.new("RGB", (1600, 1400), "#F4F1EC")
draw = ImageDraw.Draw(canvas)
for index, (title, objects, direction) in enumerate(views):
    panel = render_meshes(objects, size=(800, 620), direction=direction, margin=55)
    x = (index % 2) * 800
    y = (index // 2) * 680 + 55
    canvas.paste(panel, (x, y + 30))
    draw.text((x + 400, y), title, fill="#3B3026", font=font, anchor="ma")
draw.text((800, 18), "MEALHEIRO CALDEIRAO V1 - GEOMETRIA REAL",
          fill="#3B3026", font=font, anchor="ma")
out = HERE.parents[1] / "designs/mealheiro-caldeirao-duende-v1-preview.png"
canvas.save(out)
print(out)
