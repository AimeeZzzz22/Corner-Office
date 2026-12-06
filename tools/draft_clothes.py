# Draft: new clothes for the wardrobe (for Aimee to look at before building).
# Each new piece is built on the silhouette of an existing top or bottom (so every frame of the walk already fits the
# body), recoloured, with its own pattern and details (cardigan opening, collar, scarf...). Writes the full 384x64
# blocks to /tmp/clothes/ and a preview sheet to /mnt/user-data/outputs/clothes_draft.png.
import os, colorsys
from PIL import Image, ImageDraw, ImageFont
OB = '/home/claude/game/public/assets/ob/'
TOP, BOT, BODY, EYES, HAIR = (Image.open(OB + f'parts_{k}.png').convert('RGBA') for k in ('top', 'bottom', 'body', 'eyes', 'hair'))
INK = {(58, 58, 80), (70, 70, 94)}
os.makedirs('/tmp/clothes', exist_ok=True)

def block(img, i): return img.crop((0, i * 64, 384, i * 64 + 64))
def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
def ramp(light, dark, n):
    return [tuple(round(light[k] + (dark[k] - light[k]) * (i / max(1, n - 1))) for k in range(3)) for i in range(n)]

def make(base_img, base_i, light, dark, pattern=None, detail=None):
    """recolour a base piece: its own shades, light to dark, become the new ramp; then a pattern and details"""
    b = block(base_img, base_i).copy(); px = b.load()
    shades = sorted({px[x, y][:3] for y in range(64) for x in range(384) if px[x, y][3] and px[x, y][:3] not in INK}, key=lum, reverse=True)
    new = dict(zip(shades, ramp(light, dark, len(shades))))
    for y in range(64):
        for x in range(384):
            c = px[x, y]
            if not c[3] or c[:3] in INK: continue
            col, fx, fy = x // 16, x % 16, y % 32
            nc = new[c[:3]]
            if pattern: nc = pattern(col, fx, fy, nc, shades.index(c[:3]) / max(1, len(shades) - 1)) or nc
            px[x, y] = nc + (255,)
    if detail: detail(b)
    return b
def facing(col): return 'right' if col < 6 else 'back' if col < 12 else 'left' if col < 18 else 'front'
def frames(b, fn):
    """call fn(draw-put, col, row) for every frame: put(x, y, colour) in frame coordinates (only on cloth pixels unless force)"""
    px = b.load()
    for row in (0, 1):
        for col in range(24):
            ox, oy = col * 16, row * 32
            def put(x, y, c, force=False):
                if 0 <= x < 16 and 0 <= y < 32 and (force or (px[ox + x, oy + y][3] and px[ox + x, oy + y][:3] not in INK)): px[ox + x, oy + y] = c + (255,)
            def has(x, y): return 0 <= x < 16 and 0 <= y < 32 and px[ox + x, oy + y][3] > 0
            fn(put, has, col, row)
def torso_rows(has, x0=3, x1=12):
    return [y for y in range(20, 30) if any(has(x, y) for x in range(x0, x1 + 1))]

# ---------------------------------------------------------------- the designs
TEE = (250, 248, 242)
def cardigan_detail(tee=TEE, button=(150, 110, 80)):
    def d(b):
        def fn(put, has, col, row):
            if facing(col) != 'front': return
            ys = torso_rows(has)
            for y in ys[1:-1]: put(7, y, tee); put(8, y, tee)          # the open front shows the tee
            for y in ys[2:-1:2]: put(6, y, button)
        frames(b, fn)
    return d
def dots(col, x, y, c, k):
    return (250, 246, 236) if (x + 2 * y) % 4 == 0 and y % 2 == 0 else None
def argyle(col, x, y, c, k):
    return (236, 150, 170) if (x + y) % 4 == 0 or (x - y) % 4 == 0 else None
def breton(col, x, y, c, k):
    return (46, 64, 118) if y % 2 == 0 else (248, 246, 240)
def turtleneck(b):
    def fn(put, has, col, row):
        ys = torso_rows(has)
        if not ys: return
        top = ys[0]; f = facing(col)
        xs = range(6, 10) if f in ('front', 'back') else range(7, 10) if f == 'right' else range(6, 9)
        for x in xs: put(x, top - 1, (120, 70, 124), True)
        for x in (xs[0] - 1, xs[-1] + 1): put(x, top - 1, (58, 58, 80), True)
    frames(b, fn)
def scarf(b):
    def fn(put, has, col, row):
        ys = torso_rows(has)
        if not ys: return
        top = ys[0]
        for x in range(3, 13):
            if has(x, top): put(x, top, (214, 56, 66)); put(x, top + 1, (180, 40, 54))
        if facing(col) == 'front': put(10, top + 2, (214, 56, 66)); put(10, top + 3, (214, 56, 66)); put(10, top + 4, (246, 210, 120))
        if facing(col) == 'back': put(5, top + 2, (180, 40, 54)); put(5, top + 3, (214, 56, 66))
    frames(b, fn)
def blazer(b):
    def fn(put, has, col, row):
        if facing(col) != 'front': return
        ys = torso_rows(has)
        if not ys: return
        t = ys[1] if len(ys) > 1 else ys[0]
        put(7, t, TEE); put(8, t, TEE); put(7, t + 1, (150, 104, 66)); put(8, t + 1, (150, 104, 66)); put(8, t + 2, (240, 220, 180))
    frames(b, fn)
def plaid(col, x, y, c, k):
    if x % 4 == 1 or y % 3 == 0: return (88, 70, 120) if (x % 4 == 1 and y % 3 == 0) else (150, 60, 70)
    return None
def knit(col, x, y, c, k):
    return (220, 204, 176) if (x + y) % 2 == 0 and k < 0.6 else None

BASE_TOP, BASE_SKIRT, BASE_PANTS = 7, 32, 0
TOPS = [
    ('奶油开衫', '奶油色开衫，里面一件白T（2026 年开衫回潮）', 'shop', make(TOP, BASE_TOP, (246, 234, 210), (214, 194, 160), detail=cardigan_detail())),
    ('草绿开衫', '草绿色开衫（2026 的流行色之一）', 'shop', make(TOP, BASE_TOP, (142, 200, 112), (88, 148, 72), detail=cardigan_detail())),
    ('波点开衫', '藏青色波点开衫', 'shop', make(TOP, BASE_TOP, (84, 102, 160), (52, 66, 116), dots, cardigan_detail(button=(250, 220, 120)))),
    ('菱格毛衣', '酒红菱格毛衣，有点"图书馆员"风', 'shop', make(TOP, BASE_TOP, (176, 66, 88), (128, 42, 62), argyle)),
    ('梅子高领', '梅子紫高领毛衣（今冬的颜色）', 'shop', make(TOP, BASE_TOP, (170, 108, 172), (120, 70, 124), detail=turtleneck)),
    ('海魂衫', '蓝白条纹海魂衫', 'shop', make(TOP, BASE_TOP, (248, 246, 240), (220, 218, 214), breton)),
    ('红围巾毛衣', '奶白毛衣配红围巾 · 冬季限定（12 月）', 'season', make(TOP, BASE_TOP, (244, 238, 226), (208, 198, 182), detail=scarf)),
    ('驼色小西装', '驼色小西装 · 升到实习生二级的奖励', 'promo', make(TOP, BASE_TOP, (206, 160, 110), (160, 116, 74), detail=blazer)),
]
BOTS = [
    ('格纹半身裙', '酒红格纹半身裙', 'shop', make(BOT, BASE_SKIRT, (196, 84, 92), (150, 56, 66), plaid)),
    ('燕麦针织裙', '燕麦色针织半身裙（针织裙是今年的趋势）', 'shop', make(BOT, BASE_SKIRT, (236, 222, 196), (196, 178, 146), knit)),
    ('藏青阔腿裤', '藏青阔腿西裤，配西装', 'promo', make(BOT, BASE_PANTS, (72, 86, 130), (48, 58, 96))),
]
for i, (n, _, _, b) in enumerate(TOPS): b.save(f'/tmp/clothes/top_{i}.png')
for i, (n, _, _, b) in enumerate(BOTS): b.save(f'/tmp/clothes/bottom_{i}.png')

# ---------------------------------------------------------------- preview
def person(top=None, bottom=None, col=18, hair=6):
    f = Image.new('RGBA', (16, 32), (0, 0, 0, 0))
    for img, i in ((BODY, 1), (EYES, 2)): f.alpha_composite(img.crop((col * 16, i * 64, col * 16 + 16, i * 64 + 32)))
    for b in (bottom, top):
        if b is not None: f.alpha_composite(b.crop((col * 16, 0, col * 16 + 16, 32)))
    f.alpha_composite(HAIR.crop((col * 16, hair * 64, col * 16 + 16, hair * 64 + 32)))
    return f
DEF_BOTTOM = block(BOT, 0); DEF_TOP = block(TOP, 7)
TAG = {'shop': ('网店', (110, 160, 210)), 'season': ('季节限定', (214, 90, 100)), 'promo': ('升职奖励', (220, 170, 60))}
F = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 20, index=2)
Fs = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 15, index=2)
Ft = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 28, index=2)
items = [(n, d, k, b, None) for (n, d, k, b) in TOPS] + [(n, d, k, None, b) for (n, d, k, b) in BOTS]
pairs = {'奶油开衫': 1, '草绿开衫': 0, '波点开衫': 0, '菱格毛衣': 0, '梅子高领': 1, '海魂衫': 0, '红围巾毛衣': 1, '驼色小西装': 2}   # which new bottom to show it with
Z = 7; cw = 3 * 16 * Z + 40; ch = 32 * Z - 60 + 90
cols = 3; rows = (len(items) + cols - 1) // cols
out = Image.new('RGB', (cols * cw + 40, 80 + rows * ch), (255, 250, 240)); D = ImageDraw.Draw(out)
D.text((24, 18), '新衣服 · 草稿（正面 / 侧面 / 背面）', font=Ft, fill=(59, 47, 42))
for i, (n, d, k, tb, bb) in enumerate(items):
    x0 = 20 + (i % cols) * cw; y0 = 74 + (i // cols) * ch
    D.rounded_rectangle([x0, y0, x0 + cw - 16, y0 + ch - 12], 12, fill=(246, 238, 224))
    top = tb if tb is not None else DEF_TOP
    bot = BOTS[pairs[n]][3] if tb is not None and n in pairs else bb if bb is not None else DEF_BOTTOM
    for j, col in enumerate((18, 0, 6)):
        p = person(top, bot, col).resize((16 * Z, 32 * Z), Image.NEAREST).crop((0, 12 * Z, 16 * Z, 32 * Z))
        out.paste(p, (x0 + 10 + j * 16 * Z, y0 + 4), p)
    ty = y0 + 20 * Z + 6
    lab, c = TAG[k]; tw = D.textlength(lab, font=Fs)
    D.text((x0 + 12, ty), n, font=F, fill=(59, 47, 42)); nx = x0 + 18 + D.textlength(n, font=F)
    D.rounded_rectangle([nx, ty + 4, nx + tw + 14, ty + 26], 8, fill=c); D.text((nx + 7, ty + 5), lab, font=Fs, fill=(255, 255, 255))
    D.text((x0 + 12, ty + 30), d, font=Fs, fill=(93, 82, 76))
out.save('/mnt/user-data/outputs/clothes_draft.png'); print(out.size)
