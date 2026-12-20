# 把 Gemini 生的物件圖卡表（art/raw3/）切成單張：img/obj/<名稱>.webp
# python3 make_obj.py
import pathlib
from PIL import Image, ImageDraw, ImageChops, ImageFilter
ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "img" / "obj"; OUT.mkdir(parents=True, exist_ok=True)
SHEETS = {
 "s5": (3, 3, "蘋果 梨子 草莓 橘子 香蕉 葡萄 西瓜 毛毛蟲 蝴蝶".split()),
 "s6": (3, 3, "公車 消防車 拖拉機 計程車 警車 救護車 小汽車 小貓 兔子".split()),
 "s7": (3, 3, "大象 小狗 飯糰 麵包 餅乾 甜甜圈 蛋糕 糖果 籃子".split()),
 "s8": (3, 3, "花椰菜 玉米 茄子 紅蘿蔔 蜜蜂 蜘蛛 瓢蟲 螞蟻 蝸牛".split()),
 "s9": (3, 3, "青蛙 魚 星星 紅球 黃球 藍球 禮物 盤子 聖誕襪".split()),
 "s10": (3, 2, "紅杯 橘杯 黃杯 綠杯 藍杯 聖誕樹".split()),
}
ALPHA = set("紅杯 橘杯 黃杯 綠杯 藍杯 聖誕樹 紅球 黃球 藍球 星星 毛毛蟲 蝴蝶".split())
def trim(im, pad=0.06):
    bg = Image.new("RGB", im.size, "white")
    box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 18 else 0).getbbox()
    im = im.crop(box); s = int(max(im.size) * (1 + 2 * pad))
    sq = Image.new("RGB", (s, s), "white"); sq.paste(im, ((s - im.width) // 2, (s - im.height) // 2)); return sq
def cut(im):
    im = im.convert("RGB"); w, h = im.size
    for xy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        ImageDraw.floodfill(im, xy, (255, 0, 255), thresh=28)
    r, g, b = im.split()
    mask = Image.eval(ImageChops.multiply(ImageChops.multiply(r, ImageChops.invert(g)), b), lambda v: 0 if v > 200 else 255)
    return mask.filter(ImageFilter.GaussianBlur(1.2))
for key, (cols, rows, names) in SHEETS.items():
    sh = Image.open(ROOT / "art" / "raw3" / f"{key}.jpg").convert("RGB"); W, H = sh.size
    for i, n in enumerate(names):
        c, r = i % cols, i // cols
        cell = trim(sh.crop((c * W // cols, r * H // rows, (c + 1) * W // cols, (r + 1) * H // rows)))
        size = 520 if n == "聖誕樹" else 240
        cell = cell.resize((size, size), Image.LANCZOS)
        if n in ALPHA:
            a = cut(cell); cell = cell.convert("RGBA"); cell.putalpha(a)
        cell.save(OUT / f"{n}.webp", quality=80, method=6)
print(len(list(OUT.glob("*.webp"))), "張", sum(f.stat().st_size for f in OUT.glob("*.webp")) // 1024, "KB")
