"""Mealheiro caldeirão paramétrico para o duende Meshy original.

Unidades em milímetros. Gera corpo, ouro, tampa e teste funcional da rosca.
"""
from pathlib import Path
import json
import math
import numpy as np
import manifold3d as md
import trimesh

HERE = Path(__file__).resolve().parent
OUT = HERE / "stl"
OUT.mkdir(parents=True, exist_ok=True)


def union(items):
    result = items[0]
    for item in items[1:]:
        result += item
    return result


def egg(center, radii, segments=64, rotation=(0, 0, 0)):
    result = md.Manifold.sphere(1, segments).scale(radii)
    if any(rotation):
        result = result.rotate(rotation)
    return result.translate(center)


def cylinder(radius, height, center=(0, 0, 0), segments=128, top_radius=None):
    top = radius if top_radius is None else top_radius
    return (md.Manifold.cylinder(height, radius, top, circular_segments=segments)
            .translate(center))


def torus(major, minor, segments=128, tube_segments=28):
    circle = [[major + minor * math.cos(2 * math.pi * i / tube_segments),
               minor * math.sin(2 * math.pi * i / tube_segments)]
              for i in range(tube_segments)]
    return md.CrossSection([circle]).revolve(segments)


def capsule_slot(length, width, height, z):
    radius = width / 2
    straight = md.Manifold.cube((length - width, width, height), True).translate((0, 0, z))
    ends = [cylinder(radius, height, (x, 0, z - height / 2), 64)
            for x in (-(length - width) / 2, (length - width) / 2)]
    return union([straight, *ends])


def helical_ridge(radius_inner, radius_outer, pitch, turns, z0,
                  profile_height=1.45, segments_per_turn=96):
    """Rosca helicoidal trapezoidal fechada, adequada a FDM."""
    steps = int(turns * segments_per_turn) + 1
    section = [(-profile_height / 2, radius_inner),
               (-profile_height * .28, radius_outer),
               (profile_height * .28, radius_outer),
               (profile_height / 2, radius_inner)]
    vertices = []
    for i in range(steps):
        theta = 2 * math.pi * turns * i / (steps - 1)
        center_z = z0 + pitch * turns * i / (steps - 1)
        for dz, radius in section:
            vertices.append((radius * math.cos(theta), radius * math.sin(theta), center_z + dz))
    faces = []
    cols = len(section)
    for i in range(steps - 1):
        for j in range(cols):
            a = i * cols + j
            b = i * cols + (j + 1) % cols
            c = (i + 1) * cols + (j + 1) % cols
            d = (i + 1) * cols + j
            faces.extend(((a, b, c), (a, c, d)))
    tri_faces = list(faces)
    # triangula as tampas quadrangulares
    tri_faces.extend(((0, 2, 1), (0, 3, 2)))
    base = (steps - 1) * cols
    tri_faces.extend(((base, base + 1, base + 2), (base, base + 2, base + 3)))
    tri_array = np.asarray(tri_faces, dtype=np.uint32)
    tri_array[:, [1, 2]] = tri_array[:, [2, 1]]
    mesh = md.Mesh(np.asarray(vertices, dtype=np.float32), tri_array)
    ridge = md.Manifold(mesh)
    assert ridge.volume() > 0, (ridge.status(), ridge.volume())
    return ridge


def export(name, shape):
    data = shape.to_mesh()
    mesh = trimesh.Trimesh(data.vert_properties[:, :3], data.tri_verts, process=True)
    mesh.remove_unreferenced_vertices()
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0, name
    mesh.export(OUT / f"{name}.stl")
    return mesh


# Corpo oco: perfil exterior e cavidade revolvidos.
outer_profile = [[0, 10], [45, 10], [57, 16], [66, 36], [70, 58],
                 [67, 78], [60, 96], [59, 103], [62, 106], [62, 112], [0, 112]]
inner_profile = [[0, 18], [42, 18], [54, 22], [63, 40], [67, 58],
                 [64, 76], [57, 94], [54, 120], [0, 120]]
body = md.CrossSection([outer_profile]).revolve(192)
interior = md.CrossSection([inner_profile]).revolve(192)
body -= interior

# Rebordo pronunciado e cobertura fina para moedas.
rim = torus(59.5, 4.5).translate((0, 0, 104.5))
coin_deck = cylinder(55.0, 3.0, (0, 0, 101.5), 192)
body += rim + coin_deck

# Três pés estáveis, coplanares em Z=0.
feet = []
for angle in (270, 30, 150):
    a = math.radians(angle)
    feet.append(cylinder(6.3, 18, (48 * math.cos(a), 48 * math.sin(a), 0),
                         64, top_radius=8.2))
body += union(feet)

# Abertura inferior e reforço para rosca interna.
bottom_opening = cylinder(40.0, 20, (0, 0, -1), 192)
collar = cylinder(48.0, 14, (0, 0, 0), 192) - cylinder(39.8, 15, (0, 0, -.5), 192)
body += collar
female_cutter = helical_ridge(39.25, 41.35, 3.2, 2.55, 2.4, 1.65)
body -= bottom_opening + female_cutter

# Ranhura funcional 45 × 5 mm, atravessa moedas e cobertura.
slot = capsule_slot(45, 5, 14, 105)
body -= slot

# Argolas laterais e respetivos apoios.
side_rings = []
for side in (-1, 1):
    ring = torus(10.5, 2.2, 96, 24).rotate((0, 90, 0)).translate((side * 70, 0, 62))
    side_rings.append(ring)
    body += egg((side * 67.2, 0, 62), (3.2, 5.0, 5.0), 56)
gold = union(side_rings)

# Trevo dourado em relevo frontal, robusto para bico de 0,4 mm.
clover_parts = []
for x, z in ((-8, 68), (8, 68), (-7, 81), (7, 81)):
    clover_parts.append(egg((x, -67.8, z), (8.6, 2.0, 9.0), 64))
clover_parts.append(egg((0, -67.7, 56), (2.8, 1.8, 13.0), 56, (0, 0, -8)))
gold += union(clover_parts)
gold_body_inlays = gold

# Monte dourado baixo e moedas em alturas variadas. A camada continua fina e
# deixa livre a zona frontal esquerda onde o duende se senta.
cap_clip = md.Manifold.cube((120, 120, 14)).translate((-60, -60, 102.8))
gold_mound = egg((0, 0, 99.0), (54, 54, 12.5), 96) ^ cap_clip
coin_specs = [
    (-38, -8, 7, 107.0, -7, 8), (-25, 8, 8, 108.0, 6, -9),
    (-12, -8, 7, 109.0, -5, 8), (3, 10, 8, 109.5, 7, 5),
    (18, -6, 7, 110.0, -8, -5), (34, 8, 8, 108.0, 6, 9),
    (-35, 22, 7, 107.5, 9, -4), (-19, 27, 8, 109.0, -7, 5),
    (0, 27, 7, 110.0, 5, -8), (21, 25, 8, 109.0, -6, 7),
    (37, 21, 6.5, 107.0, 8, -4), (-43, 6, 6.5, 106.5, -4, 7),
    (43, -1, 6.8, 107.0, 5, -6), (-10, -29, 8, 108.5, -8, 6),
    (15, -27, 7, 109.5, 7, -5), (34, -20, 7.5, 108.0, -5, 8),
]
coins = []
for x, y, radius, z, tilt_x, tilt_y in coin_specs:
    coin = egg((x, y, z), (radius, radius, 1.35), 64,
               rotation=(tilt_x, tilt_y, 0))
    # pequeno relevo central legível sem textura fina
    emblem = egg((x, y, z + 1.15), (radius * .42, radius * .42, .45), 48)
    coins.append(coin + emblem)
gold += gold_mound + union(coins)
gold -= slot
# Só as decorações laterais são recortadas no corpo. O monte e as moedas
# assentam sobre o tampo, evitando uma fronteira booleana coplanar instável.
body -= gold_body_inlays

# Tampa roscada: núcleo, rosca externa, flange e pega rebaixada.
lid_core = cylinder(38.6, 11.5, (0, 0, 1.8), 192)
male_thread = helical_ridge(38.35, 39.55, 3.2, 2.55, 3.2, 1.35)
lid_flange = cylinder(43.0, 2.2, (0, 0, 0), 192)
lid = lid_core + male_thread + lid_flange
finger_recess = capsule_slot(30, 5.5, 2.0, 1.5)
lid -= finger_recess

# Teste de rosca: componentes reais isolados do conjunto final.
thread_test_female = collar - female_cutter
thread_test_male = lid

meshes = {
    "caldeirao_corpo": export("caldeirao_corpo", body),
    "caldeirao_ouro": export("caldeirao_ouro", gold),
    "tampa_roscada": export("tampa_roscada", lid),
    "teste_rosca_femea": export("teste_rosca_femea", thread_test_female),
    "teste_rosca_macho": export("teste_rosca_macho", thread_test_male),
}

# Validações dimensionais e geométricas.
assert abs(meshes["caldeirao_corpo"].bounds[0, 2]) < .01
assert meshes["caldeirao_corpo"].extents[0] <= 150
report = {
    "unit": "mm",
    "target_printer": "Snapmaker U1",
    "nominal_nozzle_mm": .4,
    "cauldron_max_diameter_mm": 140,
    "cauldron_height_mm": round(float(meshes["caldeirao_corpo"].bounds[1, 2]), 2),
    "wall_nominal_mm": 3,
    "coin_slot_mm": [45, 5],
    "bottom_opening_mm": 80,
    "thread": {"pitch_mm": 3.2, "turns": 2.55, "radial_clearance_mm": .3,
               "physical_tested": False},
    "duende_source_expected_mm": [40.203, 48.535, 56.313],
    "duende_scale": 1.15,
    "duende_target_height_mm": 64.76,
    "mesh_checks": {name: {"watertight": True, "winding_consistent": True,
                            "faces": len(mesh.faces),
                            "bounds_mm": np.round(mesh.bounds, 2).tolist()}
                    for name, mesh in meshes.items()},
    "snapmaker_slicer_tested": False,
}
(HERE / "geometry.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
