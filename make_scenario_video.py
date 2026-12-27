import math
import os
import random
import subprocess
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
font = ImageFont.truetype(font_path, 48)
small = ImageFont.truetype(font_path, 26)
tiny = ImageFont.truetype(font_path, 21)

random.seed(11)
particles = [(random.randrange(W), random.randrange(H), random.uniform(0.2, 1.8), random.uniform(0, math.tau)) for _ in range(180)]


def glow(draw, cx, cy, radius, color, alpha=255):
    for r in range(radius, 0, -5):
        a = int(alpha * (1 - r / (radius + 1)))
        draw.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(color[0], color[1], color[2], a))


def draw_character(draw, cx, cy, scale, colors, pose=0, role="alex"):
    outline = (12, 12, 24, 255)
    skin = (244, 193, 166, 255)
    if role == "athena":
        outline = (44, 55, 82, 255)
        skin = (238, 212, 196, 255)
    elif role == "loki":
        outline = (9, 18, 24, 255)
        skin = (223, 205, 190, 255)
    elif role == "primordial":
        outline = (5, 5, 12, 255)
        skin = (28, 24, 38, 255)
    # legs and body
    draw.line((cx-18*scale, cy+80*scale, cx-28*scale, cy+145*scale), fill=outline, width=max(5, int(12*scale)))
    draw.line((cx+18*scale, cy+80*scale, cx+30*scale, cy+145*scale), fill=outline, width=max(5, int(12*scale)))
    draw.polygon([(cx-48*scale, cy-20*scale), (cx+48*scale, cy-20*scale), (cx+38*scale, cy+85*scale), (cx-38*scale, cy+85*scale)], fill=outline)
    draw.polygon([(cx-40*scale, cy-14*scale), (cx+40*scale, cy-14*scale), (cx+31*scale, cy+78*scale), (cx-31*scale, cy+78*scale)], fill=colors)
    if role == "alex":
        # Orange hood, navy seams, turquoise hood cord and highlights.
        draw.arc((cx-43*scale, cy-32*scale, cx+43*scale, cy+46*scale), 185, 355, fill=(40,54,74,255), width=max(3, int(5*scale)))
        draw.line((cx-18*scale, cy+8*scale, cx-18*scale, cy+75*scale), fill=(213,92,32,255), width=max(2, int(4*scale)))
        draw.line((cx+18*scale, cy+8*scale, cx+18*scale, cy+75*scale), fill=(213,92,32,255), width=max(2, int(4*scale)))
        draw.ellipse((cx-21*scale, cy+70*scale, cx+21*scale, cy+88*scale), fill=(218,101,40,255), outline=(121,45,27,255), width=max(2, int(3*scale)))
        draw.line((cx-17*scale, cy+82*scale, cx+17*scale, cy+82*scale), fill=(246,150,77,255), width=max(2, int(3*scale)))
    elif role == "athena":
        # Silver divine armor, blue gem, plume, and spear silhouette.
        draw.polygon([(cx-42*scale,cy-12*scale),(cx,cy+12*scale),(cx+42*scale,cy-12*scale),(cx+30*scale,cy+82*scale),(cx-30*scale,cy+82*scale)], fill=(190,204,221,255), outline=outline)
        draw.ellipse((cx-10*scale,cy+18*scale,cx+10*scale,cy+38*scale), fill=(94,195,255,255), outline=(244,251,255,255), width=max(2,int(4*scale)))
        draw.line((cx+55*scale,cy-70*scale,cx+78*scale,cy+140*scale), fill=(205,220,232,255), width=max(3,int(7*scale)))
        for yy in (-50, -20, 10, 40, 70):
            draw.line((cx-26*scale,cy+yy*scale,cx+26*scale,cy+(yy+18)*scale), fill=(100,128,160,255), width=max(2,int(3*scale)))
    elif role == "loki":
        # Black-green ancient armor, gold clasps, emerald brooch.
        draw.polygon([(cx-44*scale,cy-16*scale),(cx+44*scale,cy-16*scale),(cx+32*scale,cy+78*scale),(cx-32*scale,cy+78*scale)], fill=(15,42,34,255), outline=(6,10,13,255))
        draw.line((cx,cy-10*scale,cx,cy+78*scale), fill=(102,145,64,255), width=max(2,int(5*scale)))
        draw.polygon([(cx-12*scale,cy+8*scale),(cx+12*scale,cy+8*scale),(cx,cy+27*scale)], fill=(62,230,137,255), outline=(230,255,210,255))
        for yy in (38,55):
            draw.line((cx-28*scale,cy+yy*scale,cx+28*scale,cy+yy*scale), fill=(79,99,57,255), width=max(2,int(4*scale)))
    elif role == "primordial":
        # Colossal shadow skin with golden cracks and a star-filled silhouette.
        draw.polygon([(cx-55*scale,cy-20*scale),(cx+55*scale,cy-20*scale),(cx+40*scale,cy+90*scale),(cx-40*scale,cy+90*scale)], fill=(8,7,15,255), outline=(230,180,64,255))
        for dx in (-28,-8,18,33):
            draw.line((cx+dx*scale,cy-12*scale,cx+(dx+6)*scale,cy+18*scale,cx+(dx-4)*scale,cy+43*scale,cx+(dx+8)*scale,cy+82*scale), fill=(225,169,62,255), width=max(2,int(4*scale)))
    # arms
    draw.line((cx-40*scale, cy, cx-70*scale-pose*12*scale, cy+70*scale), fill=outline, width=max(5, int(14*scale)))
    draw.line((cx+40*scale, cy, cx+70*scale+pose*12*scale, cy+65*scale), fill=outline, width=max(5, int(14*scale)))
    # head
    draw.ellipse((cx-38*scale, cy-78*scale, cx+38*scale, cy-10*scale), fill=outline)
    draw.ellipse((cx-32*scale, cy-72*scale, cx+32*scale, cy-16*scale), fill=skin)
    # messy hair
    hair = (23,36,69,255)
    if role == "loki":
        hair = (13,15,22,255)
        for dx in (-32,-22,-12,12,22,32):
            draw.polygon([(cx+dx*scale,cy-55*scale),(cx+(dx-8)*scale,cy-5*scale),(cx+(dx+8)*scale,cy-58*scale)], fill=hair)
    elif role == "athena":
        hair = (194,210,224,255)
        draw.polygon([(cx-38*scale,cy-68*scale),(cx-30*scale,cy-18*scale),(cx+30*scale,cy-18*scale),(cx+38*scale,cy-68*scale)], fill=hair)
        # Divinely carved helmet with a blue crest.
        draw.polygon([(cx-42*scale,cy-70*scale),(cx+42*scale,cy-70*scale),(cx+35*scale,cy-40*scale),(cx-35*scale,cy-40*scale)], fill=(183,201,216,255), outline=(74,98,126,255))
        draw.polygon([(cx-46*scale,cy-68*scale),(cx+46*scale,cy-68*scale),(cx+55*scale,cy-88*scale),(cx-55*scale,cy-88*scale)], fill=(95,168,220,255))
    else:
        for dx, dy, ang in [(-25,-70,-2),(0,-78,0),(24,-70,2),(-10,-82,-1),(12,-84,1)]:
            draw.polygon([(cx+dx*scale,cy+dy*scale),(cx+(dx-10*scale)*scale,cy+(dy-25*scale)*scale),(cx+(dx+16*scale)*scale,cy+(dy-8*scale)*scale)], fill=hair)
    if role == "alex":
        # Messy navy hair with clearly visible turquoise tips.
        draw.polygon([(cx-34*scale,cy-66*scale),(cx-28*scale,cy-82*scale),(cx-12*scale,cy-72*scale),(cx-5*scale,cy-86*scale),(cx+8*scale,cy-74*scale),(cx+28*scale,cy-84*scale),(cx+35*scale,cy-62*scale)], fill=(27,43,77,255))
        draw.line((cx-28*scale,cy-72*scale,cx-14*scale,cy-82*scale), fill=(43,190,190,255), width=max(2,int(4*scale)))
        draw.line((cx+18*scale,cy-74*scale,cx+32*scale,cy-82*scale), fill=(43,190,190,255), width=max(2,int(4*scale)))
    # eyes
    eye_white = (255,255,255,255)
    pupil = (26,28,40,255)
    if role == "athena":
        eye_white = (205,236,255,255)
        pupil = (70,184,255,255)
    elif role == "loki":
        eye_white = (221,235,212,255)
        pupil = (74,224,136,255)
    elif role == "primordial":
        eye_white = (255,210,89,255)
        pupil = (255,245,190,255)
    draw.ellipse((cx-17*scale,cy-48*scale,cx-7*scale,cy-38*scale), fill=eye_white)
    draw.ellipse((cx+7*scale,cy-48*scale,cx+17*scale,cy-38*scale), fill=eye_white)
    draw.ellipse((cx-14*scale,cy-45*scale,cx-10*scale,cy-41*scale), fill=pupil)
    draw.ellipse((cx+10*scale,cy-45*scale,cx+14*scale,cy-41*scale), fill=pupil)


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
        # Zeus: white hair and beard, golden armor, raised hand and lightning.
        zx=625
        d.ellipse((zx-42,250,zx+42,334), fill=(221,205,184,255), outline=(38,46,72,255), width=5)
        d.polygon([(zx-48,278),(zx-20,240),(zx+20,240),(zx+48,278),(zx+38,340),(zx-38,340)], fill=(224,220,203,255))
        d.polygon([(zx-38,330),(zx+38,330),(zx+55,430),(zx-55,430)], fill=(124,91,44,255), outline=(238,202,112,255), width=5)
        d.ellipse((zx-68,210,zx+68,270), fill=(228,224,206,255))
        d.polygon([(zx-55,210),(zx-30,180),(zx-10,215),(zx+10,180),(zx+30,215),(zx+55,210),(zx+42,260),(zx-42,260)], fill=(238,234,218,255))
        d.line((zx+45,350,zx+115,245), fill=(232,210,169,255), width=12)
        d.line((zx+115,245,zx+155,175), fill=(180,220,255,255), width=7)
    elif kind == "athena":
        glow(d,cx,300,210,(75,170,255),150)
        draw_character(d,cx,370,.85,(210,220,236,255),1,"athena")
        d.polygon([(cx-100,210),(cx-70,40),(cx-20,190)], fill=(218,226,240,255))
    elif kind == "loki":
        draw_character(d,cx,410,.95,(24,48,42,255),0,"loki")
        glow(d,cx-50,360,140,(90,255,150),80)
    elif kind == "egypt":
        d.ellipse((-100,100,W+100,650), fill=(82,26,36,255))
        d.polygon([(180,550),(420,230),(660,550)], fill=(202,147,92,255))
        d.polygon([(660,550),(880,290),(1040,550)], fill=(220,166,104,255))
        d.ellipse((1080,110,1180,210), fill=(190,48,62,255))
        # Anubis
        d.ellipse((970,380,1040,450), fill=(20,20,28,255))
        d.polygon([(990,390),(950,330),(1000,350)], fill=(20,20,28,255))
        d.polygon([(1020,390),(1060,330),(1010,350)], fill=(20,20,28,255))
        d.polygon([(965,410),(1045,410),(1060,520),(950,520)], fill=(23,27,35,255), outline=(178,142,67,255), width=5)
        d.ellipse((960,330,1050,420), fill=(31,27,29,255), outline=(18,18,24,255), width=5)
        d.ellipse((980,360,995,374), fill=(255,210,73,255))
        d.ellipse((1015,360,1030,374), fill=(255,210,73,255))
        d.polygon([(995,390),(1015,390),(1005,405)], fill=(135,88,52,255))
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
    elif kind == "symbol":
        draw_character(d,cx-100,410,.9,(255,104,40,255),0,"alex")
        glow(d,cx+170,360,120,(255,190,55),200)
        d.ellipse((cx+130,300,cx+210,380), fill=(255,210,90,255), outline=(255,250,190,255), width=5)
        d.line((cx+170,300,cx+170,380), fill=(120,70,20,255), width=5)
    elif kind in ("warning","confront","battle"):
        draw_character(d,cx-180,420,.85,(255,112,43,255),1,"alex")
        draw_character(d,cx+190,420,.85,(20,54,42,255),0,"loki")
        if kind=="battle":
            glow(d,cx,390,260,(255,170,55),160)
            d.line((cx-180,420,cx+190,420), fill=(20,220,140,200), width=22)
    elif kind in ("awakening","heir","truth","heir_awaken","ending"):
        glow(d,cx,320,260,(255,190,55),150)
        # Primordial: colossal shadow silhouette, golden cracks and ancient eyes.
        d.ellipse((cx-190,30,cx+190,520), fill=(8,7,15,255), outline=(185,139,50,255), width=5)
        for dx in (-145,-95,-45,45,95,145):
            d.line((cx+dx,70,cx+(dx//2),170,cx+(dx+25),280,cx+(dx//3),430),
                   fill=(244,185,74,255), width=5)
        d.ellipse((cx-210,220,cx-70,290), fill=(255,210,80,255))
        d.ellipse((cx+70,220,cx+210,290), fill=(255,210,80,255))
        d.ellipse((cx-175,238,cx-105,272), fill=(255,248,190,255))
        d.ellipse((cx+105,238,cx+175,272), fill=(255,248,190,255))
        d.line((cx-190,520,cx-250,650), fill=(6,6,12,255), width=28)
        d.line((cx+190,520,cx+250,650), fill=(6,6,12,255), width=28)
        if kind=="heir_awaken":
            glow(d,cx,390,300,(255,220,120),220)
            draw_character(d,cx,410,1,(255,100,35,255),1,"alex")
        elif kind=="ending":
            d.rectangle((0,0,W,H), fill=(0,0,0,245))
            draw_character(d,cx,390,1.1,(255,100,35,255),0,"alex")
            d.ellipse((cx-34,342,cx-12,354), fill=(255,218,100,255))
            d.ellipse((cx+12,342,cx+34,354), fill=(255,218,100,255))
            if p>0.82:
                d.rectangle((0,0,W,H), fill=(0,0,0,255))
    else:
        draw_character(d,cx,420,.9,(255,112,43,255),0,"alex")

    # title card
    d.rectangle((0,0,W,100), fill=(4,7,17,185))
    d.text((60,28), f"{index+1:02d} / 20", font=tiny, fill=(150,205,255,255))
    d.text((150,20), title, font=font, fill=(245,248,255,255))

    # subtitle panel
    words = dialogue
    max_chars = 76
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
    box_h=56+32*len(lines)
    d.rectangle((70,H-box_h-30,W-70,H-30), fill=(3,6,16,205), outline=(120,170,220,180), width=2)
    yy=H-box_h-10
    for line in lines:
        d.text((100,yy), line, font=tiny, fill=(248,248,255,255))
        yy+=32

    return img.convert("RGB")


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
    "-map","[v]","-map","[a]","-t","300","-c:v","libx264","-preset","medium","-crf","17",
    "-c:a","aac","-b:a","192k","-movflags","+faststart","output/final_5min.mp4"
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=width,height,r_frame_rate",
                "-of","default=noprint_wrappers=1","output/final_5min.mp4"])

# Produce a compact, broadly compatible phone edition.
subprocess.run([
    "ffmpeg","-y","-i","output/final_5min.mp4",
    "-vf","scale=1280:720:flags=lanczos,fps=30",
    "-profile:v","main","-level:v","4.0","-pix_fmt","yuv420p",
    "-c:v","libx264","-preset","medium","-crf","22",
    "-c:a","aac","-b:a","128k",
    "-movflags","+faststart","-t","300","output/mobile_5min.mp4"
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
