# Exports the wardrobe pieces that are in the game (demo: 20 in the shop, 3 rewards) from the drafts in
# tools/draft_wardrobe.py into public/assets/ob/wardrobe_{top,bottom,acc}.png (one 384x64 block each, like parts_*.png)
# and wardrobe.json. Run draft_wardrobe.py first (it writes the blocks to /tmp/wardrobe/).
import json, os, subprocess
from PIL import Image
if not os.path.exists('/tmp/wardrobe/meta.json'): subprocess.run(['python3', '/home/claude/game/tools/draft_wardrobe.py'], check=True)
META = json.load(open('/tmp/wardrobe/meta.json'))
OB = '/home/claude/game/public/assets/ob/'
# (draft name, English name, price in coins or 0, how you get it: shop | promo | season, slot for accessories)
PICK = {
  'top': [('奶油开衫', 'Cream cardigan', 180, 'shop'), ('草绿开衫', 'Grass green cardigan', 180, 'shop'), ('波点开衫', 'Teal polka-dot cardigan', 195, 'shop'),
          ('菱格毛衣', 'Argyle sweater', 195, 'shop'), ('樱花粉卫衣', 'Cherry blossom hoodie', 165, 'shop'), ('牛仔外套', 'Denim jacket', 210, 'shop'),
          ('天蓝羽绒服', 'Sky blue puffer', 240, 'shop'),
          ('驼色小西装', 'Camel blazer', 0, 'promo'), ('红围巾毛衣', 'Sweater with a red scarf', 0, 'season')],
  'bottom': [('牛仔裤', 'Jeans', 150, 'shop'), ('燕麦针织裙', 'Oatmeal knit skirt', 150, 'shop'), ('格纹半身裙', 'Red plaid skirt', 150, 'shop'),
             ('粉色百褶裙', 'Pink pleated skirt', 150, 'shop'), ('鼠尾草绿阔腿裤', 'Sage wide-leg trousers', 165, 'shop'),
             ('藏青阔腿裤', 'Navy wide-leg trousers', 0, 'promo'), ('酒红半身裙', 'Wine red skirt', 0, 'season')],   # gifts always come as a whole outfit
  'acc': [('红色贝雷帽', 'Red beret', 110, 'shop', 'head'), ('粉色毛线帽', 'Pink bobble hat', 105, 'shop', 'head'), ('珍珠发箍', 'Pearl headband', 90, 'shop', 'head'),
          ('金色圆框眼镜', 'Round gold glasses', 120, 'shop', 'face'), ('墨镜', 'Sunglasses', 120, 'shop', 'face'),
          ('珍珠耳环', 'Pearl earrings', 100, 'shop', 'ears'), ('珍珠项链', 'Pearl necklace', 110, 'shop', 'neck'), ('白手套', 'White gloves', 80, 'shop', 'hands'),
          ('圣诞帽', 'Santa hat', 0, 'season', 'head')],
}
HOW_NOTE = {'promo': ('Reach Intern II', '升到实习生二级'), 'season': ('A December gift', '12 月的冬日礼物')}
out = {}
for kind, items in PICK.items():
    names = [m[0] for m in META[kind]]
    sheet = Image.new('RGBA', (384, 64 * len(items)), (0, 0, 0, 0)); rows = []
    for i, it in enumerate(items):
        j = names.index(it[0]); b = Image.open(f'/tmp/wardrobe/{kind}_{j:02d}.png').convert('RGBA'); sheet.paste(b, (0, i * 64))
        row = {'zh': it[0], 'en': it[1], 'price': it[2], 'how': it[3]}
        if it[3] in HOW_NOTE: row['note'] = {'en': HOW_NOTE[it[3]][0], 'zh': HOW_NOTE[it[3]][1]}
        if kind == 'acc': row['slot'] = it[4]; row['hat'] = bool(META[kind][j][3])
        rows.append(row)
    sheet.save(OB + f'wardrobe_{kind}.png'); out[kind] = rows
json.dump(out, open(OB + 'wardrobe.json', 'w'), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in out.items()})
