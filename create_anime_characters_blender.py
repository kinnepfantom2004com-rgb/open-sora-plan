"""Build a Subdivision Surface character lineup and individual Blender renders.

Run with:
    blender -b --python create_anime_characters_blender.py
    OPEN_SORA_SKIP_RENDER=1 blender -b --python create_anime_characters_blender.py
"""

import math
import os

import bpy
from mathutils import Vector


ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "output", "subdivision_characters")
os.makedirs(OUT, exist_ok=True)
CHARACTER_COLLECTIONS = {}


def create_environment_map():
    width, height = 512, 256
    image = bpy.data.images.new("Studio | equirectangular environment", width=width, height=height, alpha=True, float_buffer=True)
    pixels = [0.0] * (width * height * 4)
    for y in range(height):
        v = y / (height - 1)
        horizon = 1.0 - abs(v - 0.5) * 2.0
        for x in range(width):
            u = x / (width - 1)
            base = (0.018 + 0.012 * horizon, 0.025 + 0.018 * horizon, 0.07 + 0.055 * horizon)

            def softbox(cx, cy, rx, ry, color, strength):
                dx = min(abs(u - cx), 1.0 - abs(u - cx)) / rx
                dy = abs(v - cy) / ry
                glow = math.exp(-2.5 * (dx * dx + dy * dy))
                return (
                    strength * glow * color[0],
                    strength * glow * color[1],
                    strength * glow * color[2],
                )

            warm = softbox(0.15, 0.68, 0.12, 0.16, (1.0, 0.72, 0.46), 2.8)
            cool = softbox(0.82, 0.70, 0.12, 0.15, (0.38, 0.68, 1.0), 3.0)
            top = softbox(0.50, 0.82, 0.18, 0.12, (0.58, 0.78, 1.0), 2.0)
            rim = softbox(0.50, 0.24, 0.42, 0.10, (0.16, 0.36, 1.0), 1.8)
            index = (y * width + x) * 4
            pixels[index:index + 4] = (
                base[0] + warm[0] + cool[0] + top[0] + rim[0],
                base[1] + warm[1] + cool[1] + top[1] + rim[1],
                base[2] + warm[2] + cool[2] + top[2] + rim[2],
                1.0,
            )
    image.pixels.foreach_set(pixels)
    image.pack()
    map_path = os.path.join(OUT, "studio_environment_map.png")
    image.filepath_raw = map_path
    image.file_format = "PNG"
    image.save()
    image.pack()
    return image


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def material(
    name,
    color,
    metallic=0.0,
    roughness=0.38,
    emission=0.0,
    coat_weight=0.28,
    coat_roughness=0.2,
):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Coat Weight"].default_value = coat_weight
    shader.inputs["Coat Roughness"].default_value = coat_roughness
    if emission:
        shader.inputs["Emission Color"].default_value = (*color, 1)
        shader.inputs["Emission Strength"].default_value = emission
    return mat


INK = material("Ink | midnight outline", (0.012, 0.019, 0.038), roughness=0.3)
SKIN = material("Skin | warm porcelain", (0.94, 0.65, 0.52), roughness=0.45)
SKIN_LIGHT = material("Skin | lit planes", (1.0, 0.78, 0.66), roughness=0.4)
BLUSH = material("Anime blush", (0.92, 0.23, 0.31), roughness=0.5)
WHITE = material("Eye whites", (0.96, 0.98, 1.0), roughness=0.22)
BLACK = material("Pupils", (0.008, 0.012, 0.022), roughness=0.16)
GOLD = material("Antique gold", (0.87, 0.53, 0.12), metallic=0.78, roughness=0.24)
GOLD_LIGHT = material("Gold glints", (1.0, 0.79, 0.34), metallic=0.48, roughness=0.2, emission=1.8)
BLUE_GLOW = material("Athena | radiant cyan", (0.06, 0.62, 1.0), metallic=0.2, roughness=0.2, emission=3.0)
TURQUOISE = material("Alex | turquoise highlights", (0.05, 0.82, 0.78), metallic=0.12, roughness=0.25, emission=2.4)
RED_IRIS = material("Alex | ruby irises", (0.91, 0.055, 0.16), metallic=0.2, roughness=0.18, emission=2.0)
GREEN_GLOW = material("Loki | emerald", (0.08, 0.85, 0.36), metallic=0.2, roughness=0.18, emission=2.4)
GOD_GLOW = material("Primordial | molten gold", (1.0, 0.62, 0.08), metallic=0.25, roughness=0.2, emission=3.4)
NAVY = material("Alex | midnight hair", (0.015, 0.035, 0.12), metallic=0.14, roughness=0.24)
ORANGE = material("Alex | orange hoodie", (0.92, 0.17, 0.035), roughness=0.47)
ORANGE_LIGHT = material("Hoodie | warm folds", (1.0, 0.39, 0.08), roughness=0.44)
SILVER = material("Athena | silver armor", (0.58, 0.72, 0.85), metallic=0.82, roughness=0.2)
SILVER_LIGHT = material("Athena | polished edges", (0.88, 0.95, 1.0), metallic=0.7, roughness=0.18)
GREEN = material("Loki | deep forest", (0.025, 0.19, 0.12), metallic=0.24, roughness=0.29)
GREEN_DARK = material("Loki | black leather", (0.018, 0.038, 0.042), metallic=0.22, roughness=0.3)
SHADOW = material("Primordial | void", (0.008, 0.008, 0.018), metallic=0.18, roughness=0.27)


def smooth_subdivision(obj, levels=2, render_levels=3):
    if obj.type != "MESH":
        return obj
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    mod = obj.modifiers.new("Subdivision Surface | polished anime forms", "SUBSURF")
    mod.subdivision_type = "CATMULL_CLARK"
    mod.levels = levels
    mod.render_levels = min(render_levels, 2)
    return obj


def ellipsoid(name, loc, scale, mat, subd=2):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    smooth_subdivision(obj, subd, max(2, subd + 1))
    return obj


def cube_round(name, loc, scale, mat, bevel=0.12, subd=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        b = obj.modifiers.new("Soft rounded silhouette", "BEVEL")
        b.width = bevel
        b.segments = 3
    smooth_subdivision(obj, subd, max(2, subd + 1))
    return obj


def curve(name, points, mat, radius=0.035, cyclic=False):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 16
    data.bevel_depth = radius
    data.bevel_resolution = 4
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, point in zip(spline.bezier_points, points):
        bp.co = point
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def mesh_rings(name, rings, sides, mat, subd=2):
    """Create a closed tapered, rounded form from horizontal elliptical rings."""
    verts = []
    faces = []
    for z, cx, cy, rx, ry in rings:
        for j in range(sides):
            a = math.tau * j / sides
            verts.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
    for i in range(len(rings) - 1):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(range(sides - 1, -1, -1)))
    faces.append(tuple((len(rings) - 1) * sides + j for j in range(sides)))
    mesh = bpy.data.meshes.new(name + " | control cage")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    smooth_subdivision(obj, subd, subd + 1)
    return obj


def tapered_lock(name, points, radii, mat):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 20
    data.bevel_depth = 1
    data.bevel_resolution = 5
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for i, (bp, p, radius) in enumerate(zip(spline.bezier_points, points, radii)):
        bp.co = p
        bp.radius = radius
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.data.bevel_depth = 0.07
    obj.data.materials.append(mat)
    return obj


def face(cx, z, iris_mat, eye_scale=1.0):
    y = -0.57
    for side in (-1, 1):
        ex = cx + side * 0.24
        ellipsoid("Expressive eye | dark ink rim", (ex, y, z + 0.04), (0.205 * eye_scale, 0.105, 0.29 * eye_scale), INK)
        ellipsoid("Eye | porcelain sclera", (ex, y - 0.055, z + 0.04), (0.171 * eye_scale, 0.079, 0.244 * eye_scale), WHITE)
        ellipsoid("Iris | saturated color", (ex, y - 0.126, z + 0.02), (0.105 * eye_scale, 0.054, 0.17 * eye_scale), iris_mat)
        ellipsoid("Pupil | deep glossy", (ex, y - 0.164, z + 0.005), (0.052 * eye_scale, 0.032, 0.112 * eye_scale), BLACK)
        ellipsoid("Eye catchlight | large", (ex - 0.036, y - 0.193, z + 0.091), (0.042, 0.022, 0.052), WHITE, 1)
        ellipsoid("Eye catchlight | pin", (ex + 0.038, y - 0.191, z - 0.045), (0.018, 0.014, 0.021), WHITE, 1)
        curve("Upper anime lash", [(ex - 0.17, y - 0.14, z + 0.13), (ex, y - 0.18, z + 0.30), (ex + 0.16, y - 0.12, z + 0.18)], INK, 0.027)
        curve("Fine eyebrow", [(ex - 0.13, y - 0.02, z + 0.37), (ex, y - 0.05, z + 0.42), (ex + 0.13, y - 0.02, z + 0.36)], NAVY, 0.032)
        ellipsoid("Subtle cheek blush", (ex - side * 0.12, y - 0.012, z - 0.22), (0.11, 0.018, 0.045), BLUSH, 1)
    ellipsoid("Nose bridge highlight", (cx, y - 0.04, z - 0.09), (0.047, 0.063, 0.1), SKIN_LIGHT, 1)
    curve("Gentle anime smile", [(cx - 0.13, y - 0.035, z - 0.31), (cx, y - 0.07, z - 0.37), (cx + 0.13, y - 0.035, z - 0.31)], INK, 0.025)
    curve("Lower lip glint", [(cx - 0.055, y - 0.085, z - 0.39), (cx, y - 0.092, z - 0.40), (cx + 0.055, y - 0.085, z - 0.39)], BLUSH, 0.012)


def hair_cap(cx, z, mat, style="spiky"):
    ellipsoid("Hair | sculpted crown", (cx, -0.02, z + 0.31), (0.61, 0.52, 0.52), mat)
    if style == "spiky":
        tips = [
            (-0.56, 0.18, 0.48, -0.92, 0.02, 0.79),
            (-0.39, 0.02, 0.64, -0.60, -0.08, 1.02),
            (-0.15, -0.05, 0.72, -0.28, -0.12, 1.12),
            (0.10, -0.04, 0.72, 0.18, -0.10, 1.09),
            (0.35, 0.06, 0.62, 0.62, -0.03, 0.98),
            (0.55, 0.18, 0.45, 0.91, 0.10, 0.72),
        ]
        for i, (x, y, zz, tx, ty, tz) in enumerate(tips):
            tapered_lock("Layered pointed hair lock", [(cx+x, y, z+zz), (cx+(x+tx)*0.54, ty, z+(zz+tz)*0.57), (cx+tx, ty, z+tz)],
                         [1.35, 0.82, 0.025], mat)
    else:
        for side in (-1, 1):
            tapered_lock("Long flowing hair strand", [(cx+side*0.43, 0.03, z+0.38), (cx+side*0.64, 0.08, z-0.18), (cx+side*0.70, 0.12, z-0.85)],
                         [1.25, 0.95, 0.04], mat)


def clothes_body(cx, mat, accent, name):
    mesh_rings(name + " | tailored torso", [
        (0.72, cx, 0.03, 0.22, 0.17),
        (0.92, cx, 0.02, 0.39, 0.23),
        (1.23, cx, 0.01, 0.53, 0.27),
        (1.57, cx, 0.00, 0.62, 0.29),
        (1.85, cx, 0.00, 0.72, 0.30),
        (2.03, cx, 0.01, 0.63, 0.27),
        (2.14, cx, 0.02, 0.37, 0.21),
    ], 12, mat, 2)
    for side in (-1, 1):
        shoulder = ellipsoid(name + " | rounded shoulder", (cx + side * 0.73, 0.03, 1.89), (0.34, 0.34, 0.39), mat)
        shoulder.rotation_euler[1] = side * -0.24
        arm = ellipsoid(name + " | upper sleeve", (cx + side * 0.88, -0.01, 1.43), (0.23, 0.25, 0.56), mat)
        arm.rotation_euler[1] = side * -0.19
        ellipsoid(name + " | wrist cuff", (cx + side * 0.91, -0.02, 0.96), (0.24, 0.25, 0.13), accent)


def alex(cx):
    z = 3.17
    clothes_body(cx, ORANGE, ORANGE_LIGHT, "Alex | orange hooded jacket")
    # Dark inset hood, bright piping, zipper, seams and draw cords.
    ellipsoid("Alex | deep navy hood", (cx, 0.25, 2.12), (0.68, 0.32, 0.52), NAVY)
    curve("Hood piping L", [(cx-0.38,-0.305,2.25),(cx-0.48,-0.31,1.98),(cx-0.39,-0.30,1.72)], ORANGE_LIGHT, 0.025)
    curve("Hood piping R", [(cx+0.38,-0.305,2.25),(cx+0.48,-0.31,1.98),(cx+0.39,-0.30,1.72)], ORANGE_LIGHT, 0.025)
    curve("Hoodie center zipper", [(cx,-0.31,1.98),(cx,-0.32,1.42),(cx,-0.29,0.94)], GOLD_LIGHT, 0.022)
    for zz in (1.08,1.31,1.54,1.77):
        ellipsoid("Zipper tooth", (cx,-0.34,zz), (0.027,0.018,0.038), GOLD_LIGHT, 1)
    for side in (-1,1):
        curve("Hood drawstring", [(cx+side*0.14,-0.35,2.17),(cx+side*0.17,-0.38,1.92),(cx+side*0.18,-0.38,1.69)], WHITE, 0.021)
        ellipsoid("Hood string toggle", (cx+side*0.18,-0.38,1.67), (0.045,0.035,0.07), GOLD, 1)
        for j in range(3):
            curve("Jacket fabric fold", [(cx+side*0.32,-0.3,1.84-j*0.18),(cx+side*0.42,-0.3,1.79-j*0.18),(cx+side*0.51,-0.25,1.72-j*0.18)], ORANGE_LIGHT, 0.013)
    ellipsoid("Neck", (cx,0,2.18), (0.24,0.22,0.36), SKIN)
    ellipsoid("Alex | face", (cx,-0.05,z), (0.56,0.47,0.72), SKIN)
    face(cx,z,RED_IRIS,1.08)
    hair_cap(cx,z,NAVY,"spiky")
    # Distinct turquoise streaks on the dark blue silhouette.
    for side in (-1,1):
        for j in range(2):
            curve("Turquoise hair streak", [(cx+side*(0.18+j*0.17),-0.49,z+0.77-j*0.04),
                                             (cx+side*(0.29+j*0.18),-0.51,z+0.68-j*0.07),
                                             (cx+side*(0.37+j*0.17),-0.48,z+0.56-j*0.1)], TURQUOISE, 0.024)
    ellipsoid("Alex | orange hood behind hair", (cx,0.28,z+0.05), (0.72,0.30,0.80), ORANGE, 2)
    # Draw face-framing hair again over the hood and around cheeks.
    for side in (-1,1):
        tapered_lock("Alex | long face-framing lock", [(cx+side*0.43,-0.35,z+0.55),(cx+side*0.52,-0.43,z+0.05),(cx+side*0.39,-0.3,z-0.28)],
                     [1.0,0.72,0.025], NAVY)
        curve("Alex | bright turquoise side strand", [(cx+side*0.49,-0.4,z+0.4),(cx+side*0.53,-0.44,z+0.02),(cx+side*0.42,-0.34,z-0.16)], TURQUOISE, 0.018)
    ellipsoid("Alex | hoodie emblem", (cx,-0.325,1.18), (0.14,0.025,0.10), GOLD_LIGHT, 1)


def athena(cx):
    z = 3.17
    clothes_body(cx, SILVER, GOLD, "Athena | articulated silver armor")
    # Layered breastplate with metallic contour and a sapphire centerpiece.
    cube_round("Athena | breastplate", (cx,-0.31,1.68), (0.89,0.22,0.82), SILVER, 0.15, 2)
    cube_round("Athena | central silver plate", (cx,-0.45,1.72), (0.48,0.12,0.67), SILVER_LIGHT, 0.12, 2)
    ellipsoid("Athena | sapphire cuirass gem", (cx,-0.55,1.90), (0.14,0.07,0.19), BLUE_GLOW)
    for side in (-1,1):
        curve("Athena | etched gold breastplate scroll", [(cx+side*0.39,-0.48,1.99),(cx+side*0.28,-0.5,1.77),(cx+side*0.35,-0.49,1.49)], GOLD_LIGHT, 0.022)
        ellipsoid("Athena | shoulder pauldron", (cx+side*0.75,-0.04,1.95), (0.41,0.40,0.32), SILVER_LIGHT)
        for zz in (1.76,1.91,2.06):
            ellipsoid("Athena | armor rivet", (cx+side*0.77,-0.42,zz), (0.04,0.025,0.04), GOLD_LIGHT, 1)
    ellipsoid("Athena | neck", (cx,0,2.23), (0.23,0.2,0.32), SKIN)
    ellipsoid("Athena | face", (cx,-0.08,z), (0.56,0.46,0.70), SKIN_LIGHT)
    face(cx,z,BLUE_GLOW,1.12)
    hair_cap(cx,z,SILVER,"long")
    # Full sculpted helmet dome, brow ridge, cheek guards and crest.
    ellipsoid("Athena | silver helmet dome", (cx,0.02,z+0.49), (0.68,0.53,0.39), SILVER, 3)
    ellipsoid("Athena | polished helmet brow", (cx,-0.43,z+0.22), (0.66,0.13,0.16), SILVER_LIGHT, 2)
    for side in (-1,1):
        ellipsoid("Athena | helmet cheek guard", (cx+side*0.48,-0.23,z-0.02), (0.17,0.25,0.43), SILVER, 2)
        curve("Athena | cyan engraved helmet trim", [(cx+side*0.48,-0.42,z+0.31),(cx+side*0.55,-0.43,z+0.18),(cx+side*0.52,-0.40,z-0.16)], BLUE_GLOW, 0.025)
        # Feather-shaped crown fins.
        tapered_lock("Athena | crown wing", [(cx+side*0.40,0.0,z+0.56),(cx+side*0.72,0.04,z+0.79),(cx+side*1.05,0.14,z+0.74)],
                     [0.85,0.54,0.015], BLUE_GLOW)
    ellipsoid("Athena | forehead sapphire", (cx,-0.55,z+0.39), (0.13,0.08,0.20), BLUE_GLOW)
    tapered_lock("Athena | central crest", [(cx,0.0,z+0.67),(cx,0.02,z+1.02),(cx,0.08,z+1.36)],
                 [0.85,0.42,0.01], BLUE_GLOW)
    # Floating silver wing motifs around shoulder armor.
    for side in (-1,1):
        for j in range(3):
            curve("Athena | feather etching", [(cx+side*(0.62+j*0.07),-0.35,1.95-j*0.08),
                                                (cx+side*(0.79+j*0.07),-0.38,2.02-j*0.08)], SILVER_LIGHT, 0.025)


def loki(cx):
    z = 3.17
    clothes_body(cx, GREEN, GOLD, "Loki | tailored forest-green leather")
    # Black underlayer and embroidered green panels.
    cube_round("Loki | black leather cuirass", (cx,-0.31,1.66), (0.78,0.20,0.84), GREEN_DARK, 0.13, 2)
    cube_round("Loki | emerald woven inset", (cx,-0.44,1.67), (0.49,0.11,0.63), GREEN, 0.10, 2)
    for side in (-1,1):
        curve("Loki | fine gold double piping", [(cx+side*0.32,-0.42,2.02),(cx+side*0.23,-0.48,1.72),(cx+side*0.33,-0.42,1.39)], GOLD, 0.021)
        for j in range(4):
            ellipsoid("Loki | gold coat stud", (cx+side*(0.15+j*0.025),-0.52,1.48+j*0.13), (0.025,0.018,0.025), GOLD_LIGHT, 1)
    ellipsoid("Loki | emerald brooch", (cx,-0.56,2.0), (0.13,0.07,0.18), GREEN_GLOW)
    ellipsoid("Loki | neck", (cx,0,2.20), (0.23,0.2,0.34), SKIN)
    ellipsoid("Loki | face", (cx,-0.08,z), (0.56,0.46,0.70), SKIN)
    face(cx,z,GREEN_GLOW,1.08)
    hair_cap(cx,z,INK,"long")
    # Swept dark fringe, sharp gold horn circlet and sly brow.
    for side in (-1,1):
        tapered_lock("Loki | swept fringe", [(cx+side*0.05,-0.45,z+0.72),(cx+side*0.25,-0.51,z+0.49),(cx+side*0.46,-0.44,z+0.18)],
                     [1.0,0.66,0.02], INK)
        tapered_lock("Loki | golden horn", [(cx+side*0.37,-0.02,z+0.67),(cx+side*0.53,-0.03,z+0.94),(cx+side*0.60,-0.02,z+1.22)],
                     [0.78,0.43,0.01], GOLD_LIGHT)
    # Draped black-green cape flowing behind shoulders.
    mesh_rings("Loki | sculpted shadow cape", [
        (0.55,cx,0.31,0.27,0.10),(0.80,cx,0.31,0.54,0.13),
        (1.35,cx,0.29,0.91,0.15),(1.90,cx,0.27,1.05,0.14),
        (2.18,cx,0.25,0.77,0.12),
    ], 12, GREEN_DARK, 2)
    for side in (-1,1):
        curve("Loki | cape gold border", [(cx+side*0.49,0.12,2.10),(cx+side*0.86,0.10,1.48),(cx+side*0.76,0.13,0.72)], GOLD, 0.022)


def primordial(cx):
    z = 3.45
    # Broad, ragged silhouette and layered shadow mantle.
    mesh_rings("Primordial God | colossal shadow mantle", [
        (0.22,cx,0.32,0.16,0.12),(0.55,cx,0.27,0.58,0.19),
        (1.05,cx,0.22,0.82,0.20),(1.70,cx,0.17,0.71,0.20),
        (2.30,cx,0.12,0.93,0.20),(2.75,cx,0.08,1.10,0.18),
        (3.15,cx,0.04,0.81,0.17),(3.48,cx,0.02,0.46,0.15),
    ], 16, SHADOW, 3)
    ellipsoid("Primordial God | crowned void head", (cx,0.02,z), (0.53,0.39,0.82), SHADOW, 3)
    # Many branching tendrils, each a tapered smooth curve with torn tips.
    for side in (-1,1):
        for j in range(5):
            spread = 0.73 + j*0.24
            top = 2.88 - j*0.08
            points = [(cx+side*0.65,0.18,top),
                      (cx+side*(spread+0.18),0.17,top+0.30-j*0.04),
                      (cx+side*(spread+0.44),0.20,top-0.45),
                      (cx+side*(spread+0.36),0.18,1.37-j*0.11),
                      (cx+side*(spread+0.69),0.14,0.72-j*0.08)]
            tapered_lock("Primordial God | ragged shadow tendril", points, [1.25,0.98,0.75,0.44,0.01], SHADOW)
            curve("Primordial God | gold fissure", [
                (cx+side*(0.42+j*0.10),-0.13,3.55-j*0.23),
                (cx+side*(0.27+j*0.14),-0.17,3.16-j*0.19),
                (cx+side*(0.47+j*0.10),-0.18,2.77-j*0.16),
                (cx+side*(0.36+j*0.13),-0.14,2.38-j*0.11),
            ], GOD_GLOW, 0.035 if j < 3 else 0.023)
    # Glowing golden eyes embedded in the faceless silhouette.
    for side in (-1,1):
        ellipsoid("Primordial God | blazing gold eye socket", (cx+side*0.30,-0.34,z+0.15), (0.22,0.11,0.12), GOLD)
        ellipsoid("Primordial God | molten eye", (cx+side*0.30,-0.44,z+0.15), (0.15,0.07,0.065), GOD_GLOW)
        ellipsoid("Primordial God | dark slit pupil", (cx+side*0.30,-0.505,z+0.15), (0.025,0.012,0.052), BLACK, 1)
    ellipsoid("Primordial God | ancient chest seal", (cx,-0.32,2.45), (0.23,0.10,0.30), GOLD)
    ellipsoid("Primordial God | seal core", (cx,-0.41,2.45), (0.10,0.05,0.15), GOD_GLOW)
    # Concentric medallion rings.
    for radius in (0.31,0.39):
        curve("Primordial God | sigil ring", [
            (cx+radius*math.cos(a),-0.30,2.45+radius*math.sin(a))
            for a in [math.tau*i/32 for i in range(32)]
        ], GOLD_LIGHT, 0.014, cyclic=True)


def make_character(label, x, builder):
    coll = bpy.data.collections.new(label)
    bpy.context.scene.collection.children.link(coll)
    before = set(bpy.context.scene.objects)
    builder(x)
    for obj in set(bpy.context.scene.objects) - before:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        coll.objects.link(obj)
        obj["character"] = label
        if obj.type == "MESH":
            mods = [m for m in obj.modifiers if m.type == "SUBSURF"]
            if mods:
                obj["Subdivision Surface"] = f"Catmull-Clark level {mods[0].levels}, render {mods[0].render_levels}"
    CHARACTER_COLLECTIONS[label] = coll
    return coll


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def area_light(name, loc, power, color, size, target=(0, 0, 2)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.name = name
    light.data.energy = power
    light.data.color = color
    light.data.shape = "DISK"
    light.data.size = size
    aim(light, target)
    return light


def create_atmosphere():
    scene = bpy.context.scene
    scene.eevee.use_volumetric_lights = True
    scene.eevee.use_volumetric_shadows = False
    scene.eevee.volumetric_start = 0.1
    scene.eevee.volumetric_end = 20.0
    scene.eevee.volumetric_samples = 8
    scene.eevee.volumetric_shadow_samples = 4
    scene.eevee.volumetric_tile_size = "16"
    scene.eevee.volumetric_light_clamp = 0.0

    for name, location, color, energy, target, angle in [
        ("Volumetric beam | warm key", (-5.0, -0.5, 7.5), (1.0, 0.63, 0.34), 3200, (-1.0, 0.0, 1.0), 0.48),
        ("Volumetric beam | cool rim", (4.8, 2.2, 7.2), (0.28, 0.55, 1.0), 3700, (1.1, 0.0, 1.4), 0.52),
    ]:
        bpy.ops.object.light_add(type="SPOT", location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = energy
        light.data.color = color
        light.data.shadow_soft_size = 0.45
        light.data.spot_size = angle
        light.data.spot_blend = 0.55
        light.data.volume_factor = 6.0
        aim(light, target)


def setup_scene():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 16
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 3.0
    scene.eevee.gtao_factor = 1.25
    scene.eevee.use_ssr = False
    scene.eevee.use_ssr_refraction = False
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.color_depth = "8"
    scene.world.color = (0.015, 0.021, 0.043)
    environment_map = create_environment_map()
    scene.world.use_nodes = True
    world_nodes = scene.world.node_tree.nodes
    world_nodes.clear()
    environment = world_nodes.new("ShaderNodeTexEnvironment")
    environment.name = "Studio Environment Map"
    environment.image = environment_map
    environment_texture = world_nodes.new("ShaderNodeTexCoord")
    environment_texture.name = "Environment coordinates"
    background = world_nodes.new("ShaderNodeBackground")
    background.name = "Environment illumination"
    background.inputs["Strength"].default_value = 0.35
    world_output = world_nodes.new("ShaderNodeOutputWorld")
    scene.world.node_tree.links.new(environment_texture.outputs["Normal"], environment.inputs["Vector"])
    scene.world.node_tree.links.new(environment.outputs["Color"], background.inputs["Color"])
    scene.world.node_tree.links.new(background.outputs["Background"], world_output.inputs["Surface"])
    volume = world_nodes.new("ShaderNodeVolumeScatter")
    volume.name = "Cloudy volumetric atmosphere"
    volume.inputs["Color"].default_value = (0.50, 0.64, 0.92, 1.0)
    volume.inputs["Anisotropy"].default_value = 0.55
    volume.inputs["Density"].default_value = 0.006
    scene.world.node_tree.links.new(volume.outputs["Volume"], world_output.inputs["Volume"])
    # Dark indigo studio backdrop with floor seamless enough for the lineup.
    backdrop = material("Studio | deep indigo", (0.018, 0.025, 0.06), metallic=0.12, roughness=0.62)
    cube_round("Studio floor", (0, 0, -0.22), (18, 10, 0.35), backdrop, 0.10, 1)
    area_light("Key | warm softbox", (-4.2,-6.0,8.0), 1450, (1.0,0.77,0.59), 5.0)
    area_light("Fill | cool softbox", (4.8,-4.0,5.6), 1200, (0.42,0.66,1.0), 4.0)
    area_light("Rim | blue edge", (0.0,3.2,6.6), 1850, (0.16,0.43,1.0), 3.2)
    area_light("Face | soft frontal", (0.0,-7.0,4.0), 520, (1.0,0.88,0.75), 5.0)
    create_atmosphere()
    bpy.ops.object.camera_add(location=(0,-16,5.0))
    camera = bpy.context.object
    camera.name = "Camera | hero lineup"
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 13.3
    aim(camera, (0,0,2.45))
    scene.camera = camera
    scene.render.filepath = os.path.join(OUT, "anime_subdivision_lineup.png")
    scene.camera.data.lens = 55
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    # Soft compositor glow only on emissive accents.
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    render_layers = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    glare.threshold = 1.5
    glare.size = 7
    comp = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(render_layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], comp.inputs["Image"])


def render_individuals():
    scene = bpy.context.scene
    lineup_camera = scene.camera
    lineup_path = scene.render.filepath
    original_percentage = scene.render.resolution_percentage
    scene.render.resolution_percentage = 65
    for label, x, filename in [
        ("Alex", -4.35, "alex_subdivision.png"),
        ("Athena", -1.45, "athena_subdivision.png"),
        ("Loki", 1.45, "loki_subdivision.png"),
        ("Primordial God", 4.35, "primordial_god_subdivision.png"),
    ]:
        for collection_label, collection in CHARACTER_COLLECTIONS.items():
            collection.hide_render = not collection_label.startswith(label)
        bpy.ops.object.camera_add(location=(x,-9.5,3.7))
        cam = bpy.context.object
        cam.name = "Portrait Camera | " + label
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 5.2
        aim(cam, (x,0,2.55 if label != "Primordial_God" else 2.85))
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT, filename)
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 1024
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
    for collection in CHARACTER_COLLECTIONS.values():
        collection.hide_render = False
    scene.camera = lineup_camera
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = min(original_percentage, 70)
    scene.render.filepath = lineup_path
    bpy.ops.render.render(write_still=True)
    scene.render.resolution_percentage = original_percentage
    if original_percentage == 100:
        image = bpy.data.images.load(lineup_path, check_existing=False)
        image.scale(scene.render.resolution_x, scene.render.resolution_y)
        image.filepath_raw = lineup_path
        image.file_format = "PNG"
        image.save()
        bpy.data.images.remove(image)


def main():
    clear_scene()
    setup_scene()
    make_character("Alex | dark navy hair, turquoise streaks, orange hoodie", -4.35, alex)
    make_character("Athena | silver divine armor, helmet, blue eyes", -1.45, athena)
    make_character("Loki | forest-green and black leather, gold details", 1.45, loki)
    make_character("Primordial God | colossal shadow, golden eyes and cracks", 4.35, primordial)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "anime_characters_subdivision.blend"))
    if os.environ.get("OPEN_SORA_SKIP_RENDER") == "1":
        print("Saved the scene without rendering because OPEN_SORA_SKIP_RENDER=1")
    else:
        render_individuals()
    print("Saved Subdivision Surface character scene to", OUT)


if __name__ == "__main__":
    main()
