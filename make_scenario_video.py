import math
import os
import random
import subprocess
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont


W, H, FPS, DUR = 1280, 720, 24, 15
OUT = "output"
os.makedirs(OUT, exist_ok=True)

scenes = [
    ("ЗНАК ИЗ ПРОШЛОГО", "Задолго до появления первых цивилизаций существовали те, кого люди впоследствии назвали богами.", "Алекс: «Что это за место?..»", "temple"),
    ("МЕДАЛЬОН", "Алекс обнаруживает золотой медальон с тремя глазами.", "Алекс: «Он тёплый. Как будто живой». Голос: «Наконец-то ты вернулся».", "medallion"),
    ("ГОЛОС БОГОВ", "Огромный глаз открывается на каменной стене.", "Алекс: «Кто ты?!» Голос: «Тот, чье имя люди боялись произносить».", "eye"),
    ("ВИДЕНИЕ ОЛИМПА", "Алекс видит древний Олимп.", "Алекс: «Это Олимп? Значит, легенды правдивы?» Афина: «Легенды — лишь обрывки правды».", "olympus"),
    ("ПРЕДУПРЕЖДЕНИЕ АФИНЫ", "Перед Алексом появляется Афина.", "Афина: «Ты пробудил то, что должно было оставаться забытым». Алекс: «Как мне это остановить?» Афина: «Найди того, кто предал богов».", "athena"),
    ("НЕЗНАКОМЕЦ", "Из темноты выходит Локи.", "Алекс: «Назови своё имя!» Незнакомец: «Локи. Бог, которого вы считаете лжецом».", "loki"),
    ("СДЕЛКА", "Локи предлагает Алексу раскрыть тайну.", "Локи: «Афина рассказала тебе только половину». Алекс: «Почему я должен тебе верить?» Локи: «Не должен. Но у тебя нет выбора».", "deal"),
    ("ЕГИПЕТСКАЯ ТАЙНА", "Алекс видит египетские пирамиды.", "Алекс: «Почему египетские боги тоже здесь?» Локи: «Потому что все они боялись одного существа».", "egypt"),
    ("ДРЕВО МИРОВ", "Перед Алексом возникает Иггдрасиль.", "Локи: «Греки называли его Хаосом. Египтяне — первозданной бездной. Мы знали его как начало всего». Алекс: «И что с ним случилось?»", "tree"),
    ("ВОЙНА БОГОВ", "Боги сражаются с огромной тенью.", "Локи: «Мы победили. Но цена оказалась ужасной». Алекс: «Кого вы уничтожили?» Локи: «Своего создателя».", "war"),
    ("ЗАПЕЧАТАННЫЙ БОГ", "Алекс и Локи подходят к гигантским воротам.", "Алекс: «Значит, он всё ещё жив?» Локи: «Он никогда не умирал».", "gate"),
    ("ЗНАК ИЗБРАННОГО", "Золотой символ появляется на руке Алекса.", "Алекс: «Что происходит со мной?!» Локи: «Теперь я понимаю... Ты не случайно нашёл медальон».", "symbol"),
    ("ВТОРОЕ ПРЕДУПРЕЖДЕНИЕ", "Афина появляется вновь и начинает разрушаться.", "Афина: «Алекс! Не слушай его!» Локи: «Она боится правды». Афина: «Он хочет занять место Первого бога!»", "warning"),
    ("НАСТОЯЩАЯ ЦЕЛЬ", "Алекс отступает от Локи.", "Алекс: «Ты использовал меня!» Локи: «Я лишь привёл тебя туда, куда ты всегда должен был прийти». Алекс: «Зачем?» Локи: «Чтобы открыть врата».", "confront"),
    ("ПРОБУЖДЕНИЕ", "Врата раскалываются.", "Первый бог: «Кто осмелился разбудить меня?» Локи: «Тот, кто вернулся за своим троном».", "awakening"),
    ("НЕОЖИДАННОЕ ПРИЗНАНИЕ", "Алекс оказывается между Локи и Первым богом.", "Первый бог: «Ты привёл ко мне моего сына». Алекс: «Что?!» Локи: «Нет... Этого не может быть».", "heir"),
    ("ИСТИНА О ПРОИСХОЖДЕНИИ", "Первый бог рассказывает Алексу правду.", "Первый бог: «Ты не человек, Алекс. Ты — последняя часть моей силы». Алекс: «Значит, вся моя жизнь была ложью?»", "truth"),
    ("ПРЕДАТЕЛЬСТВО ЛОКИ", "Локи атакует Алекса.", "Локи: «Я тысячи лет ждал этого момента!» Алекс: «Ты хотел не освободить его. Ты хотел стать им!»", "battle"),
    ("ПРОБУЖДЕНИЕ НАСЛЕДНИКА", "Алекс поднимает руку и его глаза становятся золотыми.", "Алекс: «Я не стану ни твоим оружием, ни твоим наследником». Первый бог: «Тогда кем же ты станешь?» Алекс: «Тем, кто положит конец вашей войне».", "heir_awaken"),
    ("ПОСЛЕДНЯЯ ЗАГАДКА", "Алекс смотрит прямо в камеру.", "Неизвестный голос: «Ты всё ещё думаешь, что это твоя первая жизнь?» Рассказчик: «А что, если древние боги никогда не исчезали? Продолжение следует...»", "ending"),
]

font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font = ImageFont.truetype(font_path, 40)
small = ImageFont.truetype(font_path, 26)
tiny = ImageFont.truetype(font_path, 18)

random.seed(11)
particles = [(random.randrange(W), random.randrange(H), random.uniform(0.2, 2.4), random.uniform(0, math.tau)) for _ in range(420)]


@lru_cache(maxsize=64)
def _glow_layer(radius, color, alpha):
    radius = max(1, radius)
    mask = Image.new("L", (radius * 2 + 1, radius * 2 + 1), 0)
    md = ImageDraw.Draw(mask)
    for r in range(radius, -1, -4):
        opacity = int(alpha * (1 - (r / radius) ** 2))
        md.ellipse((radius-r, radius-r, radius+r, radius+r), fill=opacity)
    layer = Image.new("RGBA", mask.size, color + (0,))
    layer.putalpha(mask)
    return layer


def glow(draw, cx, cy, radius, color, alpha=255):
    layer = _glow_layer(int(radius), tuple(color), int(alpha))
    draw._image.alpha_composite(layer, (int(cx) - radius, int(cy) - radius))


def draw_character(draw, cx, cy, scale, colors, pose=0, role="alex", golden_eyes=False):
    base = draw._image
    supersample = 2
    left = int(cx - 125 * scale)
    top = int(cy - 165 * scale)
    right = int(cx + 125 * scale)
    bottom = int(cy + 145 * scale)
    layer = Image.new("RGBA", ((right-left)*supersample, (bottom-top)*supersample), (0,0,0,0))
    draw = ImageDraw.Draw(layer, "RGBA")
    outline = (15, 17, 29, 255)
    skin = (255, 218, 198, 255)
    hair = (24, 36, 66, 255)
    eye = (72, 152, 190, 255)
    shade = (18, 31, 52, 255)
    if role == "alex":
        eye = (220, 58, 91, 255)
    if role == "athena":
        outline, skin, hair = (48, 60, 83, 255), (250, 224, 207, 255), (201, 218, 232, 255)
        eye, shade = (70, 186, 255, 255), (107, 129, 153, 255)
    elif role == "loki":
        outline, skin, hair = (10, 16, 21, 255), (239, 213, 194, 255), (17, 18, 26, 255)
        eye, shade = (67, 226, 139, 255), (21, 37, 34, 255)
    elif role == "zeus":
        outline, skin, hair = (44, 42, 49, 255), (242, 202, 169, 255), (225, 225, 216, 255)
        eye, shade = (103, 174, 236, 255), (114, 104, 92, 255)

    def pt(x, y):
        return ((cx + x * scale - left) * supersample,
                (cy + y * scale - top) * supersample)

    def polygon(points, fill, edge=outline, width=3):
        points = [pt(x, y) for x, y in points]
        draw.polygon(points, fill=fill)
        if edge:
            draw.line(points + [points[0]], fill=edge, width=max(1, int(width * scale * supersample)), joint="curve")

    def line(points, fill, width=2):
        draw.line([pt(x, y) for x, y in points], fill=fill,
                  width=max(1, int(width * scale * supersample)), joint="curve")

    def ellipse(box, fill, edge=None, width=2):
        x1, y1, x2, y2 = box
        draw.ellipse((*pt(x1, y1), *pt(x2, y2)), fill=fill, outline=edge,
                     width=max(1, int(width * scale * supersample)) if edge else 1)

    # Long hair and cape silhouettes are drawn first to keep the face in front.
    if role == "athena":
        polygon([(-32, -72), (-56, -58), (-62, 4), (-86, 75), (-78, 104),
                 (-42, 70), (-30, 8)], hair, outline, 4)
        polygon([(32, -72), (56, -58), (64, 14), (91, 78), (82, 105),
                 (43, 70), (30, 8)], hair, outline, 4)
        for x in (-71, -60, 70, 80):
            line([(x, -42), (x + (4 if x < 0 else -4), 20), (x + (12 if x < 0 else -12), 78)],
                 (239, 247, 255, 255), 2)
    elif role == "loki":
        polygon([(-30, -68), (-59, -50), (-63, 19), (-85, 92), (-69, 108),
                 (-38, 64), (-29, 8)], hair, outline, 4)
        polygon([(30, -68), (59, -50), (64, 19), (84, 91), (70, 108),
                 (38, 64), (29, 8)], hair, outline, 4)
        for x in (-54, -43, 47, 58):
            line([(x, -42), (x + 4, 18), (x + 13, 80)], (85, 94, 102, 255), 2)
    elif role == "zeus":
        polygon([(-34, -71), (-59, -50), (-70, 30), (-93, 91), (-74, 106),
                 (-42, 69), (-30, 4)], hair, outline, 4)
        polygon([(34, -71), (59, -50), (70, 30), (93, 91), (74, 106),
                 (42, 69), (30, 4)], hair, outline, 4)
        for x in (-65, -53, 53, 65):
            line([(x, -42), (x + (4 if x < 0 else -4), 20), (x + (12 if x < 0 else -12), 78)],
                 (255, 255, 246, 255), 2)
    else:
        polygon([(-31, -72), (-58, -55), (-62, 10), (-82, 82), (-68, 103),
                 (-38, 66), (-30, 4)], hair, outline, 4)
        polygon([(31, -72), (58, -55), (62, 10), (80, 82), (68, 103),
                 (38, 66), (30, 4)], hair, outline, 4)
        for x in (-53, -42, 44, 55):
            line([(x, -45), (x + (3 if x < 0 else -3), 12), (x + (10 if x < 0 else -10), 77)],
                 (59, 172, 188, 255), 2)

    # Neck and broad shoulders, with shaded cel blocks and layered costume.
    polygon([(-17, -22), (-14, 3), (-29, 14), (-44, 21), (-36, 79),
             (36, 79), (44, 21), (29, 14), (14, 3), (17, -22)], skin, outline, 4)
    polygon([(-41, 8), (-69, 17), (-94, 37), (-75, 106), (-35, 88),
             (-22, 54)], colors, outline, 5)
    polygon([(41, 8), (69, 17), (94, 37), (75, 106), (35, 88),
             (22, 54)], colors, outline, 5)
    polygon([(-28, 7), (0, 26), (28, 7), (43, 37), (34, 93),
             (0, 111), (-34, 93), (-43, 37)], colors, outline, 5)
    # Soft cel-shaded shoulder and garment planes.
    polygon([(-68, 28), (-88, 42), (-73, 91), (-49, 78)], shade, None)
    polygon([(68, 28), (88, 42), (73, 91), (49, 78)], shade, None)
    line([(-82, 44), (-71, 70), (-59, 78)], (255, 219, 154, 255) if role == "athena" else (255, 153, 74, 255), 2)
    line([(82, 44), (71, 70), (59, 78)], (255, 219, 154, 255) if role == "athena" else (255, 153, 74, 255), 2)

    if role == "alex":
        # Recognizable orange hoodie with seams, zipper, toggles, folds and hood.
        polygon([(-42, 13), (-20, 2), (0, 28), (20, 2), (42, 13),
                 (35, 99), (0, 116), (-35, 99)], (231, 100, 43, 255), outline, 4)
        polygon([(-21, 10), (0, 30), (21, 10), (14, 49), (0, 62), (-14, 49)],
                (34, 45, 62, 255), outline, 3)
        polygon([(-14, 49), (0, 61), (14, 49), (24, 101), (0, 111), (-24, 101)],
                (247, 124, 54, 255), (147, 60, 36, 255), 2)
        line([(0, 59), (0, 104)], (255, 203, 126, 255), 2)
        for y in (67, 81, 95):
            ellipse((-2, y - 1, 2, y + 2), (255, 224, 159, 255))
        line([(-32, 37), (-23, 68), (-32, 88)], (255, 166, 94, 255), 3)
        line([(32, 37), (23, 68), (32, 88)], (255, 166, 94, 255), 3)
        polygon([(-24, 92), (24, 92), (20, 113), (0, 121), (-20, 113)],
                (196, 78, 39, 255), outline, 3)
        line([(-14, 109), (0, 115), (14, 109)], (255, 184, 107, 255), 2)
    elif role == "athena":
        # Sculpted silver cuirass with layered plates, engraved lines and blue gem.
        polygon([(-41, 13), (-21, 5), (0, 28), (21, 5), (41, 13),
                 (33, 99), (0, 116), (-33, 99)], (174, 193, 214, 255), outline, 4)
        polygon([(-29, 23), (-13, 33), (-21, 80), (-38, 91)], (222, 233, 243, 255), (93, 119, 149, 255), 2)
        polygon([(29, 23), (13, 33), (21, 80), (38, 91)], (222, 233, 243, 255), (93, 119, 149, 255), 2)
        polygon([(-15, 26), (0, 39), (15, 26), (23, 85), (0, 103), (-23, 85)],
                (128, 159, 190, 255), (74, 101, 133, 255), 2)
        line([(-15, 47), (0, 59), (15, 47)], (237, 246, 255, 255), 2)
        line([(-19, 70), (0, 81), (19, 70)], (236, 199, 111, 255), 3)
        ellipse((-7, 47, 7, 62), (66, 190, 255, 255), (236, 249, 255, 255), 2)
        ellipse((-3, 49, 1, 53), (255, 255, 255, 255))
        for side in (-1, 1):
            for y in (35, 51, 67, 83):
                ellipse((side * 31 - 2, y - 2, side * 31 + 2, y + 2), (235, 205, 137, 255))
    elif role == "zeus":
        # Ivory-and-gold Olympian armor with engraved sunburst and clasps.
        polygon([(-41, 13), (-21, 5), (0, 28), (21, 5), (41, 13),
                 (33, 99), (0, 116), (-33, 99)], (119, 81, 49, 255), outline, 4)
        polygon([(-34, 21), (-20, 15), (0, 38), (20, 15), (34, 21),
                 (26, 94), (0, 109), (-26, 94)], (213, 189, 145, 255), (100, 77, 52, 255), 3)
        polygon([(-14, 33), (0, 43), (14, 33), (20, 85), (0, 98), (-20, 85)],
                (165, 127, 69, 255), (87, 68, 45, 255), 2)
        line([(-34, 32), (-26, 55), (-22, 82)], (248, 218, 150, 255), 3)
        line([(34, 32), (26, 55), (22, 82)], (248, 218, 150, 255), 3)
        for yy in (45, 64, 83):
            ellipse((-3, yy, 3, yy + 5), (255, 223, 132, 255))
    else:
        # Loki's fitted black-green leather armor and emerald clasp.
        polygon([(-41, 13), (-21, 5), (0, 29), (21, 5), (41, 13),
                 (33, 99), (0, 116), (-33, 99)], (13, 37, 33, 255), outline, 4)
        polygon([(-35, 26), (-18, 34), (-23, 91), (-38, 82)], (20, 56, 47, 255), (7, 18, 20, 255), 2)
        polygon([(35, 26), (18, 34), (23, 91), (38, 82)], (20, 56, 47, 255), (7, 18, 20, 255), 2)
        polygon([(-17, 29), (0, 42), (17, 29), (25, 89), (0, 105), (-25, 89)],
                (23, 48, 42, 255), (5, 16, 19, 255), 2)
        for y in (45, 59, 73, 87):
            line([(-24, y), (-6, y + 5), (0, y + 7), (6, y + 5), (24, y)], (116, 146, 77, 255), 2)
        polygon([(-9, 31), (0, 23), (9, 31), (0, 47)], (63, 219, 127, 255), (217, 255, 202, 255), 2)
        ellipse((-2, 28, 2, 32), (255, 255, 230, 255))
        line([(-77, 39), (-67, 56), (-60, 82)], (68, 113, 75, 255), 3)
        line([(77, 39), (67, 56), (60, 82)], (68, 113, 75, 255), 3)
        # Gold-edged straps, overlapping leather panels and a serpentine clasp.
        line([(-31, 18), (-22, 37), (-15, 53), (-9, 88)], (218, 176, 82, 255), 3)
        line([(31, 18), (22, 37), (15, 53), (9, 88)], (218, 176, 82, 255), 3)
        polygon([(-31, 97), (31, 97), (26, 115), (0, 124), (-26, 115)],
                (8, 22, 23, 255), (165, 132, 65, 255), 3)
        polygon([(-10, 99), (0, 103), (10, 99), (0, 115)],
                (68, 190, 111, 255), (234, 204, 126, 255), 2)
        # Small rune-like studs and articulated vambrace seams.
        for xx, yy in ((-29,42),(29,42),(-25,72),(25,72)):
            ellipse((xx-2,yy-2,xx+2,yy+2),(230,195,113,255))
        for side in (-1,1):
            line([(side*80,46),(side*75,60),(side*78,75)],(120,143,91,255),2)

    # Articulated sleeves and forearms give the bust a natural silhouette.
    sleeve = (186, 74, 42, 255) if role == "alex" else (
        (132, 153, 176, 255) if role == "athena" else (
            (12, 29, 28, 255) if role == "loki" else (99, 68, 42, 255)))
    sleeve_light = (255, 156, 91, 255) if role == "alex" else (
        (235, 242, 249, 255) if role == "athena" else (
            (70, 111, 83, 255) if role == "loki" else (238, 206, 144, 255)))
    polygon([(-54, 17), (-76, 24), (-91, 42), (-86, 84), (-69, 96),
             (-52, 75), (-47, 43)], sleeve, outline, 4)
    polygon([(54, 17), (76, 24), (91, 42), (86, 84), (69, 96),
             (52, 75), (47, 43)], sleeve, outline, 4)
    line([(-79, 35), (-83, 61), (-72, 82)], sleeve_light, 3)
    line([(79, 35), (83, 61), (72, 82)], sleeve_light, 3)
    line([(-60, 33), (-68, 54), (-62, 70)], outline, 2)
    line([(60, 33), (68, 54), (62, 70)], outline, 2)

    # Face silhouette, ears and warm cel shadows.
    ellipse((-40, -91, -25, -62), skin, outline, 3)
    ellipse((25, -91, 40, -62), skin, outline, 3)
    polygon([(-34, -104), (0, -116), (34, -104), (36, -70),
             (24, -48), (10, -34), (0, -31), (-12, -35), (-26, -51), (-36, -74)],
            skin, outline, 4)
    polygon([(-34, -89), (-24, -70), (-24, -52), (-12, -39), (-27, -48), (-37, -70)],
            (218, 153, 147, 255), None)
    polygon([(34, -89), (24, -70), (24, -52), (12, -39), (27, -48), (37, -70)],
            (231, 169, 157, 255), None)
    # Soft cheek blush and a delicate anime nose highlight.
    ellipse((-27, -66, -14, -60), (255, 159, 164, 74))
    ellipse((14, -66, 27, -60), (255, 159, 164, 74))
    line([(-24, -62), (-18, -61)], (255, 211, 202, 180), 1)
    line([(18, -61), (24, -62)], (255, 211, 202, 180), 1)
    line([(-1, -66), (-4, -57), (1, -55)], (171, 105, 101, 255), 1)
    line([(2, -54), (6, -55)], (255, 240, 226, 255), 1)

    # Oversized anime eyes: inked almond shapes, iris gradients, pupils and catchlights.
    for side in (-1, 1):
        x = side * 16
        tilt = 3 if side == -1 else -3
        iris = (255, 205, 76, 255) if golden_eyes else eye
        pupil = (255, 246, 202, 255) if golden_eyes else (26, 36, 54, 255)
        polygon([(x - 14, -81 + tilt), (x - 8, -90 + tilt), (x + 2, -92 + tilt),
                 (x + 12, -87 - tilt), (x + 15, -79 - tilt), (x + 9, -70),
                 (x - 5, -69), (x - 13, -73)],
                (255, 252, 248, 255), (27, 24, 33, 255), 2)
        ellipse((x - 6, -91, x + 9, -69), iris, (25, 28, 38, 255), 1)
        ellipse((x - 3, -86, x + 6, -70), pupil)
        ellipse((x - 4, -87, x + 1, -82), (255, 255, 255, 255))
        ellipse((x + 3, -77, x + 7, -73), (255, 255, 255, 255))
        line([(x - 14, -87), (x - 8, -93), (x + 1, -94), (x + 12, -88)], outline, 2)
        line([(x - 12, -72), (x - 7, -68)], outline, 1)
        line([(x + 8, -69), (x + 13, -73)], outline, 1)
        if side == -1:
            line([(x - 9, -94), (x, -97), (x + 8, -94)], shade, 2)
    # Expressive brows and a small, cleanly inked smile.
    if role == "loki":
        line([(-29, -98), (-18, -103), (-7, -99)], outline, 3)
        line([(7, -100), (19, -103), (29, -96)], outline, 3)
        polygon([(5, -48), (18, -54), (25, -51), (17, -45)], (132, 49, 60, 255), outline, 1)
        line([(7, -48), (18, -49), (24, -51)], (255, 238, 224, 255), 1)
    elif role == "zeus":
        # White swept hair, a gold laurel circlet, and an old king's beard.
        polygon([(-41, -82), (-45, -105), (-34, -120), (-20, -114), (-7, -123),
                 (5, -111), (21, -121), (34, -116), (44, -101), (40, -82),
                 (26, -91), (12, -84), (0, -97), (-13, -84), (-27, -93)],
                hair, outline, 3)
        for points in [[(-34, -105), (-22, -114), (-10, -114)],
                       [(-8, -105), (3, -113), (14, -111)],
                       [(19, -104), (30, -110), (37, -103)]]:
            line(points, (255, 255, 248, 255), 2)
        line([(-34, -109), (-22, -112), (-10, -114), (0, -112), (12, -114), (30, -108)],
             (224, 186, 93, 255), 3)
        for x in (-22, -10, 2, 14, 25):
            ellipse((x - 2, -117, x + 2, -113), (248, 214, 132, 255))
    else:
        line([(-29, -98), (-18, -101), (-7, -98)], outline, 2)
        line([(7, -98), (18, -101), (29, -98)], outline, 2)
        line([(-6, -48), (0, -46), (6, -48)], (137, 73, 75, 255), 2)

    # Hair cap, distinctive fringe, and thin highlight strands.
    if role == "alex":
        polygon([(-39, -85), (-42, -108), (-29, -120), (-25, -109), (-15, -126),
                 (-9, -112), (2, -128), (8, -111), (21, -124), (22, -108),
                 (39, -113), (39, -86), (26, -91), (17, -81), (9, -96),
                 (0, -84), (-9, -99), (-21, -83), (-29, -96)], hair, outline, 3)
        for points in [
            [(-32, -106), (-24, -115), (-19, -116)],
            [(-14, -111), (-8, -119), (-4, -120)],
            [(6, -111), (14, -117), (18, -118)],
            [(25, -104), (32, -109), (35, -109)],
            [(-35, -90), (-27, -98), (-23, -101)],
        ]:
            line(points, (52, 196, 197, 255), 2)
        for points in [[(-30, -110), (-24, -115)], [(9, -115), (15, -119)]]:
            line(points, (161, 244, 230, 255), 1)
    elif role == "athena":
        polygon([(-41, -82), (-43, -106), (-30, -119), (-17, -115), (0, -120),
                 (18, -116), (33, -119), (43, -103), (40, -79), (28, -88),
                 (15, -84), (5, -97), (-5, -83), (-19, -94), (-29, -82)], hair, outline, 3)
        for points in [[(-35, -104), (-22, -113), (-11, -114)],
                       [(-9, -105), (2, -113), (14, -112)],
                       [(19, -104), (30, -111), (36, -106)]]:
            line(points, (247, 252, 255, 255), 2)
        # Silver helmet, temple guards, gold engraving and blue crest.
        polygon([(-44, -99), (-46, -116), (-33, -128), (0, -132),
                 (33, -128), (46, -116), (44, -99), (34, -105),
                 (25, -116), (0, -120), (-25, -116), (-34, -105)],
                (185, 203, 220, 255), (57, 75, 101, 255), 4)
        polygon([(-24, -124), (0, -130), (24, -124), (13, -119), (-13, -119)],
                (233, 242, 250, 255), (99, 122, 149, 255), 2)
        line([(-39, -113), (-27, -110), (-22, -104)], (248, 215, 132, 255), 2)
        line([(39, -113), (27, -110), (22, -104)], (248, 215, 132, 255), 2)
        polygon([(-9, -129), (0, -149), (7, -130), (16, -143), (17, -127)],
                (68, 171, 239, 255), (232, 246, 255, 255), 2)
        # Faceted sapphire and engraved silver filigree complete the helm.
        polygon([(-7, -124), (0, -132), (8, -124), (5, -113), (0, -109), (-5, -113)],
                (31, 156, 250, 255), (231, 251, 255, 255), 2)
        line([(-3, -122), (0, -128), (3, -122)], (213, 250, 255, 255), 1)
        line([(-41, -100), (-31, -91), (-22, -94)], (69, 208, 255, 255), 2)
        line([(41, -100), (31, -91), (22, -94)], (69, 208, 255, 255), 2)
        for side in (-1, 1):
            polygon([(side * 35, -104), (side * 45, -92), (side * 40, -67),
                     (side * 31, -73)], (176, 196, 216, 255), (63, 85, 112, 255), 2)
    else:
        # Loki's swept dark hair and slim twin horn ornaments.
        polygon([(-41, -82), (-45, -105), (-32, -120), (-17, -116), (-7, -126),
                 (3, -112), (19, -124), (24, -108), (40, -116), (41, -85),
                 (27, -90), (18, -82), (7, -96), (-4, -83), (-17, -98), (-29, -82)],
                hair, outline, 3)
        for points in [[(-34, -106), (-23, -115), (-13, -116)],
                       [(-7, -109), (4, -119), (14, -118)],
                       [(17, -105), (29, -113), (36, -108)]]:
            line(points, (95, 110, 106, 255), 2)
        for side in (-1, 1):
            polygon([(side * 30, -116), (side * 40, -135), (side * 35, -111)],
                    (205, 167, 81, 255), (34, 42, 39, 255), 2)
            line([(side * 36, -128), (side * 34, -119)], (255, 230, 154, 255), 1)

    if role == "zeus":
        polygon([(-29, -61), (-21, -54), (-12, -57), (0, -51), (12, -57),
                 (21, -54), (29, -61), (23, -39), (12, -24), (0, -18),
                 (-12, -24), (-23, -39)], (236, 235, 224, 255), (100, 99, 97, 255), 2)
        for points in [[(-23, -49), (-17, -38), (-11, -30)],
                       [(-8, -49), (-4, -36), (0, -24)],
                       [(9, -49), (7, -37), (4, -29)],
                       [(22, -49), (16, -38), (11, -31)]]:
            line(points, (179, 188, 194, 255), 2)

    # Foreground hair locks frame the face after helmet and fringe detailing.
    if role != "athena":
        for side in (-1, 1):
            polygon([(side * 31, -91), (side * 39, -80), (side * 35, -46),
                     (side * 27, -26), (side * 30, -62)], hair, outline, 2)
            line([(side * 33, -78), (side * 31, -54)], (55, 161, 180, 255) if role == "alex" else (83, 99, 102, 255), 1)

    # Emotion accents vary with gesture; draw raised action lines around arms.
    if pose:
        line([(-66, 27), (-86, 46), (-76, 62)], (255, 220, 176, 255), 2)
        line([(67, 26), (84, 43), (78, 60)], (255, 220, 176, 255), 2)
        if role in ("alex", "zeus"):
            # Expressive lifted hand, kept beside the face like a reaction close-up.
            line([(-63, 40), (-73, 13), (-66, -10), (-58, -30)], outline, 18)
            line([(-63, 40), (-73, 13), (-66, -10), (-58, -30)], skin, 13)
            polygon([(-69, -25), (-70, -53), (-65, -58), (-61, -37),
                     (-57, -64), (-52, -65), (-52, -39), (-47, -57),
                     (-42, -55), (-45, -34), (-39, -29), (-44, -17),
                     (-55, -12)], skin, outline, 2)
            for y in (-48, -39, -31):
                line([(-64, y), (-59, y + 2)], (183, 119, 115, 255), 1)
        elif role == "athena":
            # Guarded open palm, silver bracer and blue energy mark.
            line([(62, 40), (75, 14), (72, -9), (68, -27)], outline, 18)
            line([(62, 40), (75, 14), (72, -9), (68, -27)], skin, 13)
            polygon([(52, -26), (50, -52), (55, -57), (59, -36),
                     (62, -65), (67, -66), (69, -38), (73, -62),
                     (78, -60), (77, -34), (84, -25), (79, -12),
                     (65, -9)], skin, outline, 2)
            polygon([(55, 11), (75, 17), (72, 29), (51, 24)],
                    (185, 205, 224, 255), (75, 103, 133, 255), 2)
            line([(59, 18), (69, 20), (74, 19)], (255, 220, 142, 255), 2)

    base.alpha_composite(layer.resize((right-left, bottom-top), Image.Resampling.LANCZOS),
                         (left, top))


def cinematic_polish(img, t, index):
    arr = np.asarray(img, dtype=np.int16).copy()
    # Gentle cinematic contrast and cool-to-warm temperature lift.
    arr = ((arr - 128) * 1.08 + 128)
    arr[:, :, 0] = arr[:, :, 0] * 1.015
    arr[:, :, 2] = arr[:, :, 2] * 0.985
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    out = Image.fromarray(arr, "RGB").convert("RGBA")

    # Optical vignette.
    yy, xx = np.mgrid[0:H, 0:W]
    dx = (xx - W / 2) / (W / 2)
    dy = (yy - H / 2) / (H / 2)
    vignette = np.clip(1.0 - 0.24 * (dx * dx + dy * dy), 0.76, 1.0)
    rgba = np.asarray(out, dtype=np.float32)
    rgba[:, :, :3] *= vignette[:, :, None]
    out = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")

    # Fine film grain tied to frame, not to the scene.
    seed = (index * 1000003 + int(t * FPS * 37)) & 0xffffffff
    rng = np.random.default_rng(seed)
    grain = rng.normal(0, 1.35, (H, W, 1))
    rgba = np.asarray(out, dtype=np.float32)
    rgba[:, :, :3] = np.clip(rgba[:, :, :3] + grain, 0, 255)
    out = Image.fromarray(rgba.astype(np.uint8), "RGBA")
    return out.convert("RGB")


def draw_scene(index, t):
    title, narr, dialogue, kind = scenes[index]
    p = t / DUR
    img = Image.new("RGBA", (W,H), (8,12,26,255))
    d = ImageDraw.Draw(img, "RGBA")

    # cinematic sky and depth
    d.rectangle((0,0,W,H), fill=(8,12,26,255))
    if kind in ("olympus","egypt","tree","war","awakening","ending"):
        d.rectangle((0,0,W,H), fill=(18,22,48,255))
    for i,(x,y,sz,phase) in enumerate(particles):
        yy = (y + t*12*(i%3+1)) % H
        xx = (x + math.sin(t*0.5+phase)*20) % W
        r = int(1+sz*2)
        d.ellipse((xx-r,yy-r,xx+r,yy+r), fill=(90,180,255,120))

    cx = W//2 + int(math.sin(p*math.tau)*18)

    if kind in ("temple","medallion","eye","athena","loki","deal","gate","symbol","warning","confront","awakening","heir","truth","battle","heir_awaken","ending"):
        # temple pillars
        for x in range(-80, W+100, 190):
            zoom = int(40 + 70*p)
            d.rectangle((x,180,W and 30+x,560), fill=(24,29,48,255), outline=(86,92,118,255), width=5)
            d.rectangle((x-20,160,x+50,190), fill=(42,47,67,255))
        d.polygon([(0,620),(W,620),(W,720),(0,720)], fill=(12,15,28,255))

    if kind == "medallion":
        mx,my = cx,420
        r=62
        glow(d,mx,my,r*2,(255,185,40),220)
        d.ellipse((mx-r,my-r,mx+r,my+r), fill=(74,54,18,255), outline=(255,210,70,255), width=8)
        for ang in (-120,-20,100):
            ex=cx+int(math.cos(math.radians(ang))*25)
            ey=my+int(math.sin(math.radians(ang))*25)
            d.ellipse((ex-12,ey-8,ex+12,ey+8), fill=(12,20,30,255), outline=(255,220,80,255), width=4)
            d.ellipse((ex-3,ey-3,ex+3,ey+3), fill=(255,250,160,255))
    elif kind == "eye":
        ex,ey=cx,230
        glow(d,ex,ey,170,(255,190,55),180)
        d.ellipse((ex-250,ey-90,ex+250,ey+90), fill=(10,12,23,255), outline=(255,205,70,255), width=18)
        d.ellipse((ex-70,ey-70,ex+70,ey+70), fill=(255,196,56,255))
        d.ellipse((ex-18,ey-55,ex+18,ey+55), fill=(12,14,24,255))
    elif kind == "olympus":
        d.ellipse((-180,40,1460,520), fill=(22,31,68,255))
        d.polygon([(0,420),(220,230),(330,420)], fill=(47,57,91,255))
        d.polygon([(950,420),(1120,260),(1280,420)], fill=(51,60,94,255))
        d.rectangle((310,300,970,510), fill=(96,92,125,255), outline=(220,205,170,255), width=8)
        for x in (360,470,580,690,800,910):
            d.rectangle((x,330,x+40,510), fill=(156,148,143,255))
        d.line((640,300,640+int(math.sin(p*3)*100),0), fill=(180,220,255,255), width=6)
        # Zeus: close portrait in ivory armor, a laurel circlet and white beard.
        zx=625
        glow(d,zx,390,230,(255,193,94),100)
        draw_character(d,zx,460,1.05,(213,189,145,255),1,"zeus")
        d.line((zx+92,390,zx+155,255), fill=(232,210,169,255), width=12)
        d.line((zx+155,255,zx+194,180), fill=(180,220,255,255), width=7)
    elif kind == "athena":
        glow(d,cx,300,210,(75,170,255),150)
        draw_character(d,cx,432,2.2,(210,220,236,255),1,"athena")
        # Blue-lit spear beside the armored goddess.
        d.line((cx+190,210,cx+245,665), fill=(213,229,243,255), width=9)
        d.polygon([(cx+245,665),(cx+228,608),(cx+260,608)], fill=(222,234,245,255))
        glow(d,cx+150,300,90,(79,181,255),90)
    elif kind == "loki":
        draw_character(d,cx,445,2.2,(24,48,42,255),0,"loki")
        glow(d,cx-95,385,180,(90,255,150),100)
    elif kind == "egypt":
        d.ellipse((-100,100,W+100,650), fill=(82,26,36,255))
        d.polygon([(180,550),(420,230),(660,550)], fill=(202,147,92,255))
        d.polygon([(660,550),(880,290),(1040,550)], fill=(220,166,104,255))
        d.ellipse((1080,110,1180,210), fill=(190,48,62,255))
        # Anubis: jackal profile, striped nemes, luminous eyes and worked gold collar.
        ax,ay=1005,417
        glow(d,ax,ay-35,110,(255,157,52),90)
        d.polygon([(ax-46,ay+1),(ax+44,ay+1),(ax+69,ay+151),(ax-68,ay+151)],
                  fill=(18,22,31,255), outline=(194,150,72,255), width=5)
        d.polygon([(ax-50,ay+25),(ax,ay+49),(ax+50,ay+25),(ax+61,ay+66),(ax,ay+90),(ax-61,ay+66)],
                  fill=(166,125,59,255), outline=(245,207,118,255), width=4)
        for yy in (45,56,67):
            d.line((ax-49,ay+yy,ax,ay+yy+16,ax+49,ay+yy), fill=(247,224,160,255), width=3)
        d.ellipse((ax-42,ay-81,ax+42,ay+5), fill=(28,27,33,255), outline=(7,11,18,255), width=5)
        d.polygon([(ax-26,ay-50),(ax-60,ay-155),(ax-12,ay-89)], fill=(20,21,28,255), outline=(8,10,17,255), width=5)
        d.polygon([(ax+26,ay-50),(ax+60,ay-155),(ax+12,ay-89)], fill=(20,21,28,255), outline=(8,10,17,255), width=5)
        d.polygon([(ax-39,ay-68),(ax-34,ay-91),(ax+31,ay-91),(ax+39,ay-68),(ax+25,ay-45),(ax,ay-37),(ax-25,ay-45)],
                  fill=(24,24,31,255), outline=(8,10,17,255), width=4)
        d.ellipse((ax-28,ay-72,ax-7,ay-57), fill=(255,217,87,255), outline=(255,244,181,255), width=2)
        d.ellipse((ax+7,ay-72,ax+28,ay-57), fill=(255,217,87,255), outline=(255,244,181,255), width=2)
        d.ellipse((ax-20,ay-69,ax-14,ay-59), fill=(13,15,22,255))
        d.ellipse((ax+14,ay-69,ax+20,ay-59), fill=(13,15,22,255))
        d.polygon([(ax-16,ay-49),(ax+16,ay-49),(ax+25,ay-25),(ax,ay-15),(ax-25,ay-25)],
                  fill=(103,69,47,255), outline=(7,10,17,255), width=3)
        d.line((ax,ay-43,ax,ay-23), fill=(220,168,90,255), width=3)
        # Banded headcloth and fine gold edging.
        d.polygon([(ax-41,ay-80),(ax-54,ay-53),(ax-43,ay-36),(ax-34,ay-59)], fill=(38,73,93,255), outline=(213,174,96,255), width=3)
        d.polygon([(ax+41,ay-80),(ax+54,ay-53),(ax+43,ay-36),(ax+34,ay-59)], fill=(38,73,93,255), outline=(213,174,96,255), width=3)
        d.line((ax-48,ay-66,ax-39,ay-54), fill=(226,199,134,255), width=2)
        d.line((ax+48,ay-66,ax+39,ay-54), fill=(226,199,134,255), width=2)
    elif kind == "tree":
        glow(d,cx,330,300,(83,190,255),100)
        d.ellipse((cx-75,250,cx+75,650), fill=(25,30,34,255), outline=(180,145,90,255), width=12)
        for ang in range(-150,151,30):
            x2=cx+int(math.cos(math.radians(ang))*420)
            y2=260+int(math.sin(math.radians(ang))*210)
            d.line((cx,340,x2,y2), fill=(82,55,38,255), width=18)
        for i in range(18):
            ex=(i*137+int(p*80))%W
            ey=(i*83+30)%520
            r=70+(i%4)*20
            d.ellipse((ex-r,ey-r,ex+r,ey+r), outline=(130,170,230,180), width=3)
    elif kind == "war":
        glow(d,cx,350,360,(90,50,140),100)
        d.ellipse((cx-160,180,cx+160,650), fill=(5,8,18,255))
        for i in range(12):
            x=100+i*105+int(math.sin(p*5+i)*25)
            y=420+int(math.cos(p*4+i)*100)
            d.line((x,y,x+int(math.sin(i)*180),y+int(math.cos(i)*100)), fill=(80,150,255,220), width=8)
    elif kind == "gate":
        d.rectangle((cx-330,100,cx+330,620), fill=(18,22,35,255), outline=(173,145,82,255), width=14)
        d.rectangle((cx-270,150,cx+270,620), fill=(6,8,16,255), outline=(91,73,48,255), width=8)
        glow(d,cx,350,220,(75,155,255),100)
        for side in (-1,1):
            d.line((cx+side*260,140,cx+side*30,620), fill=(38,40,48,255), width=12)
        draw_character(d,cx-75,535,.68,(255,112,43,255),1,"alex")
        draw_character(d,cx+78,535,.68,(20,54,42,255),0,"loki")
    elif kind == "symbol":
        draw_character(d,cx-85,430,1.5,(255,104,40,255),0,"alex")
        glow(d,cx+170,360,120,(255,190,55),200)
        d.ellipse((cx+130,300,cx+210,380), fill=(255,210,90,255), outline=(255,250,190,255), width=5)
        d.line((cx+170,300,cx+170,380), fill=(120,70,20,255), width=5)
    elif kind in ("warning","confront","battle"):
        draw_character(d,cx-245,430,1.45,(255,112,43,255),1,"alex")
        draw_character(d,cx+245,430,1.45,(20,54,42,255),0,"loki")
        if kind=="battle":
            glow(d,cx,390,260,(255,170,55),160)
            d.line((cx-95,420,cx+95,420), fill=(20,220,140,200), width=22)
    elif kind in ("awakening","heir","truth","heir_awaken","ending"):
        glow(d,cx,320,260,(255,190,55),150)
        # Primordial: colossal shadow silhouette, golden cracks and ancient eyes.
        d.polygon([(cx-210,495),(cx-188,200),(cx-130,94),(cx-172,14),(cx-72,61),
                   (cx,24),(cx+74,61),(cx+171,14),(cx+131,94),(cx+189,200),(cx+211,495)],
                  fill=(8,7,15,255), outline=(185,139,50,255), width=5)
        d.ellipse((cx-135,70,cx+135,390), fill=(7,7,15,255), outline=(76,58,38,255), width=4)
        for dx in (-175,-132,-92,-48,0,48,92,132,175):
            d.line((cx+dx,100,cx+(dx//2),176,cx+(dx+25),280,cx+(dx//3),448),
                   fill=(244,185,74,255), width=4)
        for dx,dy in ((-146,150),(-115,280),(-70,365),(75,195),(121,340),(157,244)):
            d.line((cx+dx,dy,cx+dx+22,dy+18,cx+dx+11,dy+41), fill=(255,221,133,255), width=2)
        # Torn shadow tendrils fan from the shoulders and trail into the void.
        for side in (-1,1):
            for offset, width in ((0,22),(38,14),(74,10)):
                sx=cx+side*(118+offset)
                d.line((sx,182,sx+side*42,140-offset//3,sx+side*96,168,
                        sx+side*125,252,sx+side*102,340,sx+side*145,442),
                       fill=(4,5,12,255), width=width, joint="curve")
                d.line((sx,182,sx+side*42,140-offset//3,sx+side*96,168,
                        sx+side*125,252,sx+side*102,340),
                       fill=(39,33,34,255), width=max(2,width//5), joint="curve")
            # Frayed barbs and branching fissures in the cloak.
            for yy in (230,300,375,445):
                x=sx+side*int((yy-182)*0.32)
                d.line((x,yy,x+side*38,yy-22,x+side*52,yy-48),
                       fill=(5,6,13,255), width=12, joint="curve")
                d.line((x-side*4,yy+4,x+side*13,yy+24,x+side*7,yy+43),
                       fill=(8,7,15,255), width=8, joint="curve")
        # Ancient gold seal and fine chains set into the shadow's chest.
        glow(d,cx,380,88,(240,174,49),110)
        d.ellipse((cx-45,340,cx+45,430), fill=(12,10,14,255), outline=(235,181,68,255), width=5)
        d.ellipse((cx-31,354,cx+31,416), fill=(18,15,18,255), outline=(145,102,41,255), width=3)
        d.polygon([(cx,358),(cx+18,379),(cx,405),(cx-18,379)],
                  fill=(210,150,45,255), outline=(255,219,119,255), width=3)
        d.ellipse((cx-6,372,cx+6,386), fill=(255,237,150,255))
        for side in (-1,1):
            d.line((cx+side*46,362,cx+side*74,390,cx+side*46,420),
                   fill=(173,126,49,255), width=3, joint="curve")
        d.ellipse((cx-210,220,cx-70,290), fill=(255,210,80,255))
        d.ellipse((cx+70,220,cx+210,290), fill=(255,210,80,255))
        d.ellipse((cx-175,238,cx-105,272), fill=(255,248,190,255))
        d.ellipse((cx+105,238,cx+175,272), fill=(255,248,190,255))
        d.line((cx-190,520,cx-250,650), fill=(6,6,12,255), width=28)
        d.line((cx+190,520,cx+250,650), fill=(6,6,12,255), width=28)
        if kind in ("awakening","heir","truth"):
            draw_character(d,cx-265,530,.78,(255,112,43,255),1,"alex")
            draw_character(d,cx+265,530,.78,(20,54,42,255),0,"loki")
        if kind=="heir_awaken":
            glow(d,cx,390,300,(255,220,120),220)
            draw_character(d,cx,430,2.0,(255,100,35,255),1,"alex",golden_eyes=True)
        elif kind=="ending":
            d.rectangle((0,0,W,H), fill=(0,0,0,245))
            draw_character(d,cx,440,2.35,(255,100,35,255),0,"alex",golden_eyes=True)
            if p>0.82:
                d.rectangle((0,0,W,H), fill=(0,0,0,255))
    else:
        draw_character(d,cx,435,1.7,(255,112,43,255),0,"alex")

    # title card
    d.rectangle((0,0,W,100), fill=(4,7,17,185))
    d.text((60,28), f"{index+1:02d} / 20", font=tiny, fill=(150,205,255,255))
    d.text((150,20), title, font=font, fill=(245,248,255,255))

    # subtitle panel
    words = dialogue
    max_chars = 95
    lines=[]
    current=""
    for word in words.split():
        if len(current)+len(word)+1>max_chars:
            lines.append(current)
            current=word
        else:
            current=(current+" "+word).strip()
    if current:
        lines.append(current)
    box_h=36+25*len(lines)
    d.rectangle((70,H-box_h-30,W-70,H-30), fill=(3,6,16,205), outline=(120,170,220,180), width=2)
    yy=H-box_h-10
    for line in lines:
        d.text((100,yy), line, font=tiny, fill=(248,248,255,255))
        yy+=25

    # Optical finish: preserve fine anime line work while adding contrast and film depth.
    return cinematic_polish(img.convert("RGB"), t, index)


audio_files=[]
for i,(title,narr,dialogue,kind) in enumerate(scenes):
    text=(narr+" "+dialogue).replace("...", ".")
    wav=f"{OUT}/scene_{i:02d}.wav"
    subprocess.run(["espeak-ng","-v","ru","-s","150","-p","38","-w",wav,text],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    audio_files.append(wav)

# Render and encode a 24 fps master, then convert to 60 fps and 1920x1080.
raw=f"{OUT}/master.mp4"
cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
     "-r",str(FPS),"-i","pipe:0","-an","-c:v","libx264","-preset","veryfast",
     "-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",raw]
proc=subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(len(scenes)):
    for f in range(DUR*FPS):
        frame=draw_scene(i,f/FPS)
        proc.stdin.write(frame.tobytes())
proc.stdin.close()
proc.wait()

# Build exactly 15-second padded audio tracks and concatenate.
input_files=[]
for i,wav in enumerate(audio_files):
    padded=f"{OUT}/audio_{i:02d}.wav"
    subprocess.run(["ffmpeg","-y","-i",wav,"-af","apad=whole_dur=15,atrim=duration=15","-ar","48000","-ac","2",padded],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    input_files.append(padded)
with open(f"{OUT}/audio_concat.txt","w",encoding="utf8") as f:
    for wav in input_files:
        f.write(f"file '{os.path.abspath(wav)}'\n")
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",f"{OUT}/audio_concat.txt","-c:a","pcm_s16le",f"{OUT}/voice.wav"],
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

subprocess.run([
    "ffmpeg","-y","-i",raw,"-i",f"{OUT}/voice.wav",
    "-filter_complex","[0:v]scale=1920:1080:flags=lanczos,fps=60,format=yuv420p[v];[1:a]volume=1.8[a]",
    "-map","[v]","-map","[a]","-t","300","-c:v","libx264","-preset","slow","-crf","14",
    "-c:a","aac","-b:a","192k","-movflags","+faststart","output/final_5min.mp4"
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=width,height,r_frame_rate",
                "-of","default=noprint_wrappers=1","output/final_5min.mp4"])

# Produce a compact, broadly compatible phone edition.
subprocess.run([
    "ffmpeg","-y","-i","output/final_5min.mp4",
    "-vf","scale=1280:720:flags=lanczos,fps=30",
    "-profile:v","main","-level:v","4.0","-pix_fmt","yuv420p",
    "-c:v","libx264","-preset","slow","-crf","20",
    "-c:a","aac","-b:a","128k",
    "-movflags","+faststart","-t","300","output/mobile_5min.mp4"
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
