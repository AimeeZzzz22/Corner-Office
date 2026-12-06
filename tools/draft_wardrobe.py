# Draft: a full wardrobe of separate pieces (tops, bottoms, accessories) for the shop, coworker gifts, promotions,
# seasons and habit rewards, plus suggested outfits. Every piece is a full 384x64 sheet block in the character
# generator's layout (2 rows: idle, walk; 24 frames: right, back, left, front), so it fits every frame of the walk.
# Tops and bottoms reuse the silhouette of an existing piece; accessories are drawn per frame from the head and hand
# positions of the body sheet. Writes the blocks to /tmp/wardrobe/ and a preview to /mnt/user-data/outputs/.
import os, json
from PIL import Image, ImageDraw, ImageFont
exec(open('/home/claude/game/tools/draft_clothes.py').read().split('# ---------------------------------------------------------------- the designs')[0])
exec(open('/home/claude/game/tools/draft_clothes.py').read().split('# ---------------------------------------------------------------- the designs')[1].split('for i, (n, _, _, b) in enumerate(TOPS)')[0])
ACC = Image.open(OB + 'parts_acc.png').convert('RGBA')
OUT = '/tmp/wardrobe'; os.makedirs(OUT, exist_ok=True)
K = (58, 58, 80)
BODYB = block(BODY, 1); TOP7 = block(TOP, 7); EYEB = block(EYES, 2)

# ---------------------------------------------------------------- geometry per frame, from the body sheet
GEO = {}
for row in (0, 1):
    for col in range(24):
        ox, oy = col * 16, row * 32
        hp = [(x, y) for y in range(0, 23) for x in range(16) if BODYB.getpixel((ox + x, oy + y))[3]]
        top_y = min(y for _, y in hp); xs = [x for x, y in hp if y == top_y + 4]
        hands = [(x, y) for y in range(24, 29) for x in list(range(0, 4)) + list(range(12, 16))
                 if BODYB.getpixel((ox + x, oy + y))[3] and BODYB.getpixel((ox + x, oy + y))[:3] not in INK and not TOP7.getpixel((ox + x, oy + y))[3]]
        torso = [y for y in range(22, 30) if any(TOP7.getpixel((ox + x, oy + y))[3] for x in range(4, 12))]
        ep = [(x, y) for y in range(12, 24) for x in range(16) if EYEB.getpixel((ox + x, oy + y))[3] and EYEB.getpixel((ox + x, oy + y))[:3] in INK | {(0, 0, 0)}]
        ep = ep or [(x, y) for y in range(12, 24) for x in range(16) if EYEB.getpixel((ox + x, oy + y))[3]]
        eyes = []
        for side in ([p for p in ep if p[0] < 8], [p for p in ep if p[0] >= 8]):
            if side: eyes.append((min(x for x, _ in side), max(x for x, _ in side), min(y for _, y in side), max(y for _, y in side)))
        GEO[(col, row)] = dict(top=top_y, l=min(xs), r=max(xs), hands=hands, neck=torso[0] if torso else 23, eyes=eyes)

def acc(draw_fn, outline=True):
    """a new accessory block: draw_fn(put, g, f) per frame, f = facing; outlined where it sticks out on its own"""
    b = Image.new('RGBA', (384, 64), (0, 0, 0, 0)); px = b.load()
    for (col, row), g in GEO.items():
        ox, oy = col * 16, row * 32; mine = set()
        def put(x, y, c):
            x, y = int(x), int(y)
            if 0 <= x < 16 and 0 <= y < 32: px[ox + x, oy + y] = c + (255,); mine.add((x, y))
        draw_fn(put, g, facing(col))
        for (x, y) in (list(mine) if outline else []):   # a dark outline round it
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in mine and 0 <= q[0] < 16 and 0 <= q[1] < 32 and not px[ox + q[0], oy + q[1]][3]: px[ox + q[0], oy + q[1]] = K + (255,)
    return b
def recolour(img, i, mapping):
    b = block(img, i).copy(); px = b.load()
    shades = sorted({px[x, y][:3] for y in range(64) for x in range(384) if px[x, y][3] and px[x, y][:3] not in INK}, key=lum, reverse=True)
    for y in range(64):
        for x in range(384):
            c = px[x, y]
            if c[3] and c[:3] not in INK: px[x, y] = mapping(shades.index(c[:3]) / max(1, len(shades) - 1), c[:3]) + (255,)
    return b
def span(g, f, inset=0):
    """the head's columns in this frame, for a band across it (a hat covers the hair too, so it starts one wider)"""
    return range(g['l'] - 1 + inset, g['r'] + 2 - inset)

# ---------------------------------------------------------------- accessories
BEANIE = block(ACC, 1)
def dome(col, row, rows):
    """the existing beanie's silhouette in this frame (it follows the head in every frame), its top `rows` rows"""
    ox, oy = col * 16, row * 32
    pts = [(x, y) for y in range(32) for x in range(16) if BEANIE.getpixel((ox + x, oy + y))[3]]
    top = min(y for _, y in pts)
    return top, [(x, y) for (x, y) in pts if y < top + rows]
def hat(rows, paint):
    """a hat built on the dome: paint(put, pts, top, f) colours it and adds brims, bobbles, visors"""
    def d(put, g, f, col=None, row=None): pass
    b = Image.new('RGBA', (384, 64), (0, 0, 0, 0)); px = b.load()
    for (col, row) in GEO:
        ox, oy = col * 16, row * 32; mine = set()
        def put(x, y, c):
            if 0 <= x < 16 and 0 <= y < 32: px[ox + x, oy + y] = c + (255,); mine.add((x, y))
        top, pts = dome(col, row, rows)
        paint(put, pts, top, facing(col))
        for (x, y) in list(mine):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in mine and 0 <= q[0] < 16 and 0 <= q[1] < 32 and not px[ox + q[0], oy + q[1]][3]: px[ox + q[0], oy + q[1]] = K + (255,)
    return b
def beret(c1, c2):
    def p(put, pts, top, f):
        sh = 1 if f == 'right' else -1 if f == 'left' else 0
        for (x, y) in pts: put(x + sh, y, c1 if y < top + 4 else c2)
        xs = [x for x, y in pts if y == top]; put(xs[len(xs) // 2] + sh, top - 1, c2)
    return hat(5, p)
def beanie(c1, c2, pom):
    def p(put, pts, top, f):
        for (x, y) in pts: put(x, y, c2 if y >= top + 5 and x % 2 == 0 else c1 if y < top + 5 else tuple(v - 18 for v in c2))
        xs = [x for x, y in pts if y == top]; m = xs[len(xs) // 2]
        put(m, top - 1, pom); put(m - 1, top - 1, pom); put(m, top - 2, pom); put(m - 1, top - 2, pom)
    return hat(7, p)
def bucket(c1, c2):
    def p(put, pts, top, f):
        for (x, y) in pts: put(x, y, c1)
        xs = [x for x, y in pts if y == top + 4]
        for x in range(min(xs) - 1, max(xs) + 2): put(x, top + 5, c2)
    return hat(5, p)
def cap(c1, c2):
    def p(put, pts, top, f):
        for (x, y) in pts: put(x, y, c1)
        xs = [x for x, y in pts if y == top + 4]; y = top + 5
        if f == 'front': [put(x, y, c2) for x in range(min(xs) + 2, max(xs) - 1)]
        elif f == 'right': [put(x, y, c2) for x in range(max(xs) - 2, max(xs) + 3)]
        elif f == 'left': [put(x, y, c2) for x in range(min(xs) - 2, min(xs) + 3)]
        put(min(xs) + (max(xs) - min(xs)) // 2, top, c2)
    return hat(5, p)
def santa_hat():
    R, R2, W = (214, 50, 60), (176, 32, 46), (250, 248, 244)
    def p(put, pts, top, f):
        for (x, y) in pts: put(x, y, W if y >= top + 4 else (R if x < 9 else R2))
        tip = (max(x for x, y in pts) + 1) if f != 'left' else (min(x for x, y in pts) - 1)
        put(tip, top + 1, R2); put(tip, top + 2, W); put(tip + (1 if f != 'left' else -1), top + 2, W)
    return hat(6, p)
def crown(put, g, f):
    t = g['top']; xs = list(span(g, f, 3)); G1, G2, RU = (255, 207, 63), (201, 138, 18), (229, 57, 79)
    t += 2   # sits down in the hair
    for x in xs: put(x, t - 1, G2); put(x, t - 2, G1)
    for x in (xs[0], xs[len(xs) // 2], xs[-1]): put(x, t - 3, G1)
    put(xs[len(xs) // 2], t - 2, RU)
def flower_crown(put, g, f):
    t = g['top'] + 2; cols = [(255, 143, 177), (255, 213, 74), (255, 255, 255), (197, 140, 255)]
    for i, x in enumerate(span(g, f, 1)):
        if i % 2 == 0: put(x, t - 1, cols[(i // 2) % 4]); put(x, t - 2, cols[(i // 2) % 4])
        else: put(x, t - 1, (95, 174, 90))
def cat_ears(c1, c2):
    def d(put, g, f):
        t = g['top']; xs = list(span(g, f))
        for x0 in ((xs[1], xs[-3]) if f in ('front', 'back') else (xs[len(xs) // 2 - 1],)):
            put(x0, t - 2, c1); put(x0 + 1, t - 2, c1); put(x0, t - 3, c1); put(x0 + 1, t - 1, c1); put(x0, t - 1, c1)
            if f == 'front': put(x0 + 1, t - 2, c2)
    return d
def bow(c1, c2):
    def d(put, g, f):
        t = g['top'] + 2; x = g['r'] - 3 if f != 'left' else g['l'] + 1
        if f == 'back': x = g['l'] + 2
        for dx, dy in ((-2, 0), (-2, -1), (-1, 0), (1, 0), (2, 0), (2, -1), (-2, 1), (2, 1)): put(x + dx, t + dy, c1)
        put(x, t, c2); put(x - 1, t - 1, c1); put(x + 1, t - 1, c1)
    return d
def headband(c1, dots=None):
    def d(put, g, f):
        t = g['top'] + 2
        for i, x in enumerate(span(g, f, 2)): put(x, t, dots if dots and i % 2 == 0 else c1)
    return d
def star_clips(put, g, f):
    t = g['top'] + 1; Y = (255, 214, 72)
    for x in ((g['l'] + 1, g['r'] - 2) if f in ('front', 'back') else (g['l'] + 3,)):
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, -1), (0, 1)): put(x + dx, t + 2 + dy, Y)
def earrings(c1, c2):
    def d(put, g, f):
        y = g['top'] + 11
        if f == 'front': spots = (g['l'] - 1, g['r'] + 1)
        elif f == 'right': spots = (g['l'] + 3,)
        elif f == 'left': spots = (g['r'] - 3,)
        else: spots = (g['l'] - 1, g['r'] + 1)
        for x in spots: put(x, y, c1); put(x, y + 1, c2)
    return d
def necklace(c1, pend=None):
    def d(put, g, f):
        n = g['neck']
        if f == 'back': return
        xs = range(5, 11) if f == 'front' else range(7, 10) if f == 'right' else range(6, 9)
        for i, x in enumerate(xs): put(x, n + (1 if 0 < i < len(xs) - 1 else 0), c1)
        if pend and f == 'front': put(7, n + 2, pend); put(8, n + 2, pend)
    return d
def gloves(c1, c2):
    def d(put, g, f):
        for (x, y) in g['hands']: put(x, y, c1 if y < 27 else c2)
    return d
def glasses(frame, lens=None, shape='round'):
    def d(put, g, f):
        if f == 'back' or not g['eyes']: return
        boxes = []
        for (x0, x1, y0, y1) in g['eyes']:
            bx0, bx1, by0, by1 = x0 - 1, x1 + 1, y0 - 1, y1 + 1
            if shape == 'shades': bx0 -= 1; bx1 += 1; by1 += 0
            boxes.append((bx0, bx1, by0, by1))
            if shape == 'heart':
                for x in range(bx0, bx1 + 1):
                    for y in range(by0, by1 + 1): put(x, y, lens)
                put(bx0, by0, (255, 200, 220)); put((bx0 + bx1) // 2, by1 + 1, lens)
                continue
            if shape == 'star':
                cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
                for dx, dy in ((0, -2), (-2, 0), (2, 0), (-1, 2), (1, 2), (-1, -1), (1, -1), (-2, 1), (2, 1)): put(cx + dx, cy + dy, frame)
                continue
            for x in range(bx0, bx1 + 1): put(x, by0, frame); put(x, by1, frame)
            for y in range(by0, by1 + 1): put(bx0, y, frame); put(bx1, y, frame)
            if lens:
                for x in range(bx0 + 1, bx1):
                    for y in range(by0 + 1, by1): put(x, y, lens)
        if len(boxes) == 2:
            y = boxes[0][2] + 1
            for x in range(boxes[0][1] + 1, boxes[1][0]): put(x, y, frame)
        elif boxes:   # side view: the arm runs back to the ear
            b = boxes[0]; y = b[2] + 1
            rng = range(b[0] - 3, b[0]) if f == 'right' else range(b[1] + 1, b[1] + 4)
            for x in rng: put(x, y, frame)
    return acc(d, outline=False)
def glasses_recolour(frame_col, lens):
    def m(k, c): return frame_col if k < 0.5 else lens
    return recolour(ACC, 4, m)
def scarf_acc(c1, c2, tassel):
    def d(put, g, f):
        n = g['neck']
        for x in range(3, 13):
            if TOP7.getpixel((0, 0))[3] or True: pass
        xs = range(4, 12) if f in ('front', 'back') else range(5, 11)
        for x in xs: put(x, n, c1); put(x, n + 1, c2)
        if f == 'front': put(10, n + 2, c1); put(10, n + 3, c1); put(10, n + 4, tassel)
        if f == 'back': put(5, n + 2, c2); put(5, n + 3, c1)
    return d

ACCS = [
    # name, description, how you get it, block, is it a hat (hair is tucked under)
    ('红色贝雷帽', '法式贝雷帽', 'shop', beret((196, 52, 64), (150, 36, 50)), True),
    ('黑色贝雷帽', '图书馆员风', 'shop', beret((56, 54, 66), (36, 34, 44)), True),
    ('粉色毛线帽', '带毛球', 'shop', beanie((246, 168, 186), (222, 130, 156), (255, 255, 255)), True),
    ('草绿毛线帽', '带毛球', 'shop', beanie((120, 180, 96), (88, 148, 72), (250, 244, 220)), True),
    ('渔夫帽', '橄榄绿', 'shop', bucket((156, 160, 104), (124, 128, 78)), True),
    ('蓝色棒球帽', '', 'shop', cap((80, 120, 196), (52, 84, 150)), True),
    ('圣诞帽', '冬季限定', 'season', santa_hat(), True),
    ('小王冠', '升到正式员工', 'promo', acc(crown), False),
    ('花环', '春天', 'season', acc(flower_crown), False),
    ('猫耳发箍', '', 'shop', acc(cat_ears((60, 56, 70), (247, 168, 184))), False),
    ('蝴蝶结发夹', '', 'gift', acc(bow((255, 93, 143), (194, 24, 91))), False),
    ('珍珠发箍', '', 'shop', acc(headband((250, 246, 238), (226, 214, 200))), False),
    ('星星发夹', '', 'gift', acc(star_clips), False),
    ('珍珠耳环', '', 'shop', acc(earrings((250, 246, 238), (226, 214, 200))), False),
    ('金色耳坠', '', 'gift', acc(earrings((255, 207, 63), (201, 138, 18))), False),
    ('珍珠项链', '', 'shop', acc(necklace((250, 246, 238))), False),
    ('爱心项链', '情人节限定', 'season', acc(necklace((255, 207, 63), (229, 57, 79))), False),
    ('红色毛线手套', '冬季限定', 'season', acc(gloves((214, 56, 66), (176, 36, 50))), False),
    ('白手套', '', 'shop', acc(gloves((250, 248, 244), (220, 218, 214))), False),
    ('金色圆框眼镜', '', 'shop', glasses((214, 166, 50)), False),
    ('黑框眼镜', '图书馆员风', 'shop', glasses((40, 36, 44)), False),
    ('墨镜', '大镜片', 'shop', glasses((40, 36, 44), (54, 58, 84), 'shades'), False),
    ('玳瑁眼镜', '', 'shop', glasses((150, 96, 52)), False),
    ('爱心眼镜', '', 'gift', glasses((236, 90, 130), (246, 120, 160), 'heart'), False),
    ('星星眼镜', '', 'gift', glasses((255, 200, 50), None, 'star'), False),
    ('格子围巾', '冬季限定', 'season', acc(scarf_acc((196, 84, 92), (150, 56, 66), (246, 210, 120))), False),
]

# ---------------------------------------------------------------- more tops
def facing_cols(f):
    return (range(3, 13), list(range(0, 3)) + list(range(13, 16))) if f in ('front', 'back') else (range(5, 12), list(range(0, 5)) + list(range(12, 16)))
def detail_fn(fn):
    def d(b): frames(b, lambda put, has, col, row: fn(put, has, facing(col), torso_rows(has)))
    return d
def hood(put, has, f, ys):
    if not ys: return
    if f == 'back':
        for x in range(5, 11): put(x, ys[0], (0, 0, 0)) if False else None
    if f == 'front': put(6, ys[1], TEE); put(9, ys[1], TEE); put(6, ys[2], TEE); put(9, ys[2], TEE)
def hood_back(colour):
    def fn(put, has, f, ys):
        if not ys: return
        if f == 'back':
            for x in range(5, 11): put(x, ys[0], colour); put(x, ys[1], colour)
        if f == 'front': put(6, ys[1], TEE); put(9, ys[1], TEE); put(6, ys[2], TEE); put(9, ys[2], TEE)
    return detail_fn(fn)
def buttons_mid(colour, line=None):
    def fn(put, has, f, ys):
        if f != 'front' or not ys: return
        for y in ys[1:]:
            if line: put(7, y, line)
        for y in ys[1::2]: put(8, y, colour)
    return detail_fn(fn)
def zipper(colour):
    def fn(put, has, f, ys):
        if f != 'front': return
        for y in ys[1:]: put(8, y, colour)
    return detail_fn(fn)
def vest(sleeve, body):
    def fn(put, has, f, ys):
        tor, arms = facing_cols(f)
        for y in ys:
            for x in arms: put(x, y, sleeve)
        if f == 'front' and ys: put(7, ys[0], sleeve); put(8, ys[0], sleeve); put(7, ys[1], sleeve)
    return detail_fn(fn)
def sleeve_stripe(colour):
    def fn(put, has, f, ys):
        tor, arms = facing_cols(f)
        for y in ys:
            for x in arms:
                if has(x, y) and (x in (1, 14) or f in ('left', 'right')): put(x, y, colour)
        if f == 'front':
            for y in ys[1:]: put(8, y, colour)
    return detail_fn(fn)
def tie(colour, collar=(250, 248, 244)):
    def fn(put, has, f, ys):
        if f != 'front' or not ys: return
        put(7, ys[0], collar); put(8, ys[0], collar)
        for y in ys[1:]: put(7, y, colour); put(8, y, colour) if y == ys[1] else None
    return detail_fn(fn)
def suit(shirt, tie_c):
    def fn(put, has, f, ys):
        if f != 'front' or len(ys) < 3: return
        for y in ys[:2]: put(7, y, shirt); put(8, y, shirt)
        put(7, ys[1], tie_c); put(7, ys[2], tie_c)
    return detail_fn(fn)
def lunar(put_c):
    def fn(put, has, f, ys):
        if f != 'front': return
        for y in ys: put(7, y, put_c)
        for y in ys[1::2]: put(8, y, put_c)
    return detail_fn(fn)
def chain(*ds):
    def d(b):
        for x in ds: x(b)
    return d
def plaid_shirt(col, x, y, c, k): return (40, 36, 44) if (x % 3 == 0) != (y % 2 == 0) and (x % 3 == 0 or y % 2 == 0) else None
def colorblock(a, b2):
    return lambda col, x, y, c, k: (a if y < 25 else b2)
def quilt(col, x, y, c, k): return tuple(max(0, v - 34) for v in c) if y % 2 == 0 else None
def snow(col, x, y, c, k):
    if y == 25: return (60, 130, 80)
    return (250, 250, 250) if (x * 3 + y * 5) % 7 == 0 else None
def snow2(col, x, y, c, k):
    if y == 25: return (204, 52, 60)
    return (250, 250, 250) if (x * 3 + y * 5) % 7 == 0 else None
def hearts_w(col, x, y, c, k): return (255, 236, 240) if (x + y * 3) % 5 == 0 else None
def hearts(col, x, y, c, k): return (220, 50, 80) if (x + y * 3) % 5 == 0 else None
def pj_dots(col, x, y, c, k): return (255, 255, 255) if (x + y) % 3 == 0 and y % 2 else None

MORE_TOPS = [
    ('樱花粉卫衣', '连帽卫衣', 'shop', make(TOP, 7, (250, 190, 204), (222, 140, 164), detail=hood_back((214, 128, 152)))),
    ('炭灰卫衣', '连帽卫衣', 'shop', make(TOP, 7, (110, 112, 124), (80, 82, 94), detail=hood_back((70, 72, 84)))),
    ('牛仔外套', '', 'shop', make(TOP, 7, (110, 150, 206), (70, 108, 164), detail=buttons_mid((236, 210, 140)))),
    ('黄色雨衣', '下雨天 · 柠檬黄', 'shop', make(TOP, 7, (255, 232, 60), (230, 196, 30), detail=buttons_mid((80, 70, 60)))),
    ('皮夹克', '', 'shop', make(TOP, 7, (70, 66, 76), (44, 40, 50), detail=zipper((200, 204, 214)))),
    ('薄荷背心衬衫', '针织背心配白衬衫', 'shop', make(TOP, 7, (120, 214, 180), (76, 172, 140), detail=vest((250, 248, 244), None))),
    ('格子衬衫', '红黑格', 'shop', make(TOP, 7, (210, 64, 64), (164, 40, 44), plaid_shirt)),
    ('撞色毛衣', '上紫下黄', 'shop', make(TOP, 7, (150, 110, 210), (120, 84, 180), colorblock((150, 110, 214), (250, 228, 140)))),
    ('天蓝羽绒服', '', 'shop', make(TOP, 7, (150, 206, 242), (108, 168, 214), quilt)),
    ('珊瑚羽绒服', '', 'shop', make(TOP, 7, (250, 140, 120), (220, 100, 86), quilt)),
    ('圣诞毛衣', '冬季限定 · 圣诞绿配雪花', 'season', make(TOP, 7, (70, 152, 92), (46, 118, 68), snow2)),
    ('新年红上衣', '春节限定', 'season', make(TOP, 7, (220, 48, 56), (170, 30, 40), detail=lunar((255, 207, 63)))),
    ('爱心毛衣', '情人节限定 · 玫红配白心', 'season', make(TOP, 7, (228, 88, 124), (192, 60, 96), hearts_w)),
    ('运动外套', '健身累计 7 天', 'habit', make(TOP, 7, (244, 132, 60), (210, 100, 40), detail=sleeve_stripe((250, 248, 244)))),
    ('睡衣上衣', '专注累计 7 天 · 奶黄色', 'habit', make(TOP, 7, (250, 238, 170), (226, 206, 130), pj_dots)),
    ('衬衫领带', '实习生三级 · 淡蓝衬衫', 'promo', make(TOP, 7, (200, 222, 246), (164, 192, 226), detail=tie((200, 50, 64)))),
    ('藏青西装', '正式员工', 'promo', make(TOP, 7, (72, 86, 136), (48, 58, 100), detail=suit((250, 248, 244), (200, 50, 64)))),
]
def jeans(col, x, y, c, k): return (150, 186, 230) if x in (7, 8) and y < 30 else None
def cord(col, x, y, c, k): return tuple(max(0, v - 22) for v in c) if x % 2 == 0 else None
def pleat(col, x, y, c, k): return tuple(max(0, v - 30) for v in c) if x % 2 == 0 else None
def side_stripe(col, x, y, c, k): return (250, 248, 244) if x in (3, 12) else None
def pocket(col, x, y, c, k): return (130, 120, 80) if x in (4, 11) and y == 29 else None
MORE_BOTS = [
    ('牛仔裤', '', 'shop', make(BOT, 0, (96, 136, 196), (66, 100, 156), jeans)),
    ('黑色紧身裤', '', 'shop', make(BOT, 0, (64, 62, 72), (40, 38, 48))),
    ('卡其工装裤', '', 'shop', make(BOT, 0, (196, 176, 120), (160, 140, 92), pocket)),
    ('灯芯绒裤', '棕色', 'shop', make(BOT, 0, (170, 120, 80), (140, 96, 60), cord)),
    ('鼠尾草绿阔腿裤', '', 'shop', make(BOT, 0, (140, 192, 144), (106, 158, 110))),
    ('薰衣草格纹裤', '', 'shop', make(BOT, 0, (176, 150, 226), (140, 116, 196), plaid)),
    ('粉色百褶裙', '', 'shop', make(BOT, 32, (250, 190, 204), (222, 140, 164), pleat)),
    ('白色网球裙', '', 'shop', make(BOT, 32, (250, 250, 248), (220, 220, 226), pleat)),
    ('橄榄绿半身裙', '', 'shop', make(BOT, 32, (124, 134, 72), (96, 104, 52))),
    ('酒红半身裙', '图书馆员风', 'shop', make(BOT, 32, (126, 40, 64), (98, 28, 48))),
    ('运动裤', '健身累计 7 天', 'habit', make(BOT, 0, (180, 184, 194), (140, 144, 156), side_stripe)),
    ('睡裤', '专注累计 7 天 · 奶黄色', 'habit', make(BOT, 0, (250, 238, 170), (226, 206, 130), pj_dots)),
]
OVERRIDE = {   # pulled apart from look-alikes
    '红围巾毛衣': ('麻灰毛衣配红围巾 · 冬季限定（12 月）', make(TOP, 7, (184, 182, 188), (146, 144, 152), detail=scarf)),
    '波点开衫': ('湖蓝波点开衫', make(TOP, 7, (54, 150, 170), (34, 112, 132), dots, cardigan_detail(button=(250, 220, 120)))),
}
TOPS = [(n, OVERRIDE[n][0], k, OVERRIDE[n][1]) if n in OVERRIDE else (n, d, k, b) for (n, d, k, b) in TOPS]
ALL_TOPS = [(n, d, k, b) for (n, d, k, b) in TOPS] + MORE_TOPS
ALL_BOTS = [(n, d, k, b) for (n, d, k, b) in BOTS] + MORE_BOTS
meta = {'top': [], 'bottom': [], 'acc': []}
for i, (n, d, k, b) in enumerate(ALL_TOPS): b.save(f'{OUT}/top_{i:02d}.png'); meta['top'].append([n, d, k])
for i, (n, d, k, b) in enumerate(ALL_BOTS): b.save(f'{OUT}/bottom_{i:02d}.png'); meta['bottom'].append([n, d, k])
for i, (n, d, k, b, hat) in enumerate(ACCS): b.save(f'{OUT}/acc_{i:02d}.png'); meta['acc'].append([n, d, k, hat])
json.dump(meta, open(f'{OUT}/meta.json', 'w'), ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- preview
HAIRS = [6, 2, 10, 14]
def dress(top=None, bot=None, accs=(), col=18, hair=6, hat=False):
    f = Image.new('RGBA', (16, 32), (0, 0, 0, 0))
    for img, i in ((BODY, 1), (EYES, 2)): f.alpha_composite(img.crop((col * 16, i * 64, col * 16 + 16, i * 64 + 32)))
    for b in (bot, top):
        if b is not None: f.alpha_composite(b.crop((col * 16, 0, col * 16 + 16, 32)))
    h = HAIR.crop((col * 16, hair * 64, col * 16 + 16, hair * 64 + 32))
    if hat:   # tuck the hair under the hat, like the game does
        a = accs[0].crop((col * 16, 0, col * 16 + 16, 32)); hp = h.load()
        for x in range(16):
            ys = [y for y in range(32) if a.getpixel((x, y))[3]]
            edge = max(ys) if ys else -1
            for y in range(0, edge + 1): hp[x, y] = (0, 0, 0, 0)
    f.alpha_composite(h)
    for a in accs: f.alpha_composite(a.crop((col * 16, 0, col * 16 + 16, 32)))
    return f
PLAIN_T, PLAIN_B = block(TOP, 7), block(BOT, 0)
TAG = {'shop': ('网店', (110, 160, 210)), 'season': ('限定', (214, 90, 100)), 'promo': ('升职', (220, 170, 60)), 'gift': ('同事送', (150, 120, 200)), 'habit': ('坚持', (90, 170, 120))}
OUTFITS = [   # suggested outfits (each piece sold on its own): name, top, bottom, accessories
    ('冬日通勤', '奶油开衫', '燕麦针织裙', ['珍珠发箍', '珍珠耳环', '金色圆框眼镜']), ('图书馆员', '菱格毛衣', '酒红半身裙', ['黑色贝雷帽', '黑框眼镜']),
    ('周末出门', '牛仔外套', '粉色百褶裙', ['蝴蝶结发夹', '墨镜']), ('下雪啦', '天蓝羽绒服', '牛仔裤', ['粉色毛线帽', '红色毛线手套', '格子围巾']),
    ('圣诞节', '圣诞毛衣', '格纹半身裙', ['圣诞帽']), ('升职那天', '藏青西装', '藏青阔腿裤', ['小王冠', '玳瑁眼镜']),
    ('健身房', '运动外套', '运动裤', ['蓝色棒球帽']), ('休息日', '睡衣上衣', '睡裤', ['猫耳发箍']),
]
TN = {n: b for (n, d, k, b) in ALL_TOPS}; BN = {n: b for (n, d, k, b) in ALL_BOTS}; AN = {n: (b, h) for (n, d, k, b, h) in ACCS}
F = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 15, index=2)
Fs = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 12, index=2)
Fh = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 22, index=2)
Ft = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 30, index=2)
Z = 5; CW, CH = 2 * 16 * Z + 16, 26 * Z + 52; NC = 7
def section(items, y, title, render):
    D.text((24, y), title, font=Fh, fill=(59, 47, 42)); y += 36
    for i, it in enumerate(items):
        x0 = 20 + (i % NC) * (CW + 8); y0 = y + (i // NC) * (CH + 8)
        D.rounded_rectangle([x0, y0, x0 + CW, y0 + CH], 10, fill=(246, 238, 224))
        for j, col in enumerate((18, 6)):
            p = render(it, col).resize((16 * Z, 32 * Z), Image.NEAREST).crop((0, 6 * Z, 16 * Z, 32 * Z))
            out.paste(p, (x0 + 6 + j * 16 * Z, y0 + 4), p)
        lab, c = TAG[it[2]]; n = it[0]
        D.text((x0 + 8, y0 + CH - 44), n, font=F, fill=(59, 47, 42))
        tw = D.textlength(lab, font=Fs); D.rounded_rectangle([x0 + CW - tw - 16, y0 + CH - 42, x0 + CW - 6, y0 + CH - 24], 6, fill=c); D.text((x0 + CW - tw - 11, y0 + CH - 42), lab, font=Fs, fill=(255, 255, 255))
        if it[1]: D.text((x0 + 8, y0 + CH - 22), it[1], font=Fs, fill=(110, 98, 90))
    return y + ((len(items) + NC - 1) // NC) * (CH + 8) + 14
H = 80 + 4 * 40 + ((len(ALL_TOPS) + NC - 1) // NC + (len(ALL_BOTS) + NC - 1) // NC + (len(ACCS) + NC - 1) // NC) * (CH + 8) + 60 + 2 * (CH + 30)
out = Image.new('RGB', (20 + NC * (CW + 8) + 12, H), (255, 250, 240)); D = ImageDraw.Draw(out)
total = len(ALL_TOPS) + len(ALL_BOTS) + len(ACCS)
D.text((24, 16), f'衣柜 · 草稿（{total} 件单品，每件单独卖；左正面、右背面）', font=Ft, fill=(59, 47, 42))
y = 70
y = section(ALL_TOPS, y, f'上衣 · {len(ALL_TOPS)} 件', lambda it, col: dress(it[3], PLAIN_B, col=col))
y = section(ALL_BOTS, y, f'下装 · {len(ALL_BOTS)} 件', lambda it, col: dress(PLAIN_T, it[3], col=col))
y = section(ACCS, y, f'饰品 · {len(ACCS)} 件（帽子、发饰、首饰、手套、眼镜、围巾）', lambda it, col: dress(PLAIN_T, PLAIN_B, [it[3]], col=col, hat=it[4]))
D.text((24, y), '推荐搭配（只是建议，单品分开买，怎么搭都行）', font=Fh, fill=(59, 47, 42)); y += 36
OW = (out.width - 40) // 4
for i, (n, tn, bn, an) in enumerate(OUTFITS):
    x0 = 20 + (i % 4) * OW; y0 = y + (i // 4) * (CH + 30)
    D.rounded_rectangle([x0, y0, x0 + OW - 10, y0 + CH + 22], 10, fill=(240, 230, 246))
    accs = [AN[a][0] for a in an]; hat = AN[an[0]][1] if an else False
    for j, col in enumerate((18, 0, 6)):
        p = dress(TN[tn], BN[bn], accs, col=col, hat=hat).resize((16 * Z, 32 * Z), Image.NEAREST).crop((0, 6 * Z, 16 * Z, 32 * Z))
        out.paste(p, (x0 + 6 + j * 16 * Z, y0 + 4), p)
    D.text((x0 + 8, y0 + CH - 18), n, font=F, fill=(59, 47, 42)); D.text((x0 + 8, y0 + CH + 2), ' + '.join([tn, bn] + an), font=Fs, fill=(110, 98, 90))
out = out.crop((0, 0, out.width, y + 2 * (CH + 30) + 10))
out.save('/mnt/user-data/outputs/wardrobe_draft.png'); print(out.size, total)
