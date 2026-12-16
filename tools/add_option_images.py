# 把選項示意圖（images/NN-Xa.png，例如 01-1a.png）壓縮後嵌入 index.html。
# 用法：python3 -I tools/add_option_images.py <圖片資料夾>   （預設 ./images）
# 沒有示意圖的選項，遊戲會先用結果圖（NN-X）代替。
import base64, io, json, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "images")
html_path = os.path.join(ROOT, "index.html")

imgs = {}
for name in sorted(os.listdir(folder)):
    m = re.fullmatch(r"(\d\d-[1-3]a)\.(png|jpe?g|webp)", name, re.I)
    if not m:
        continue
    im = Image.open(os.path.join(folder, name)).convert("RGB")
    w = 480
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=74, optimize=True, progressive=True)
    imgs[m.group(1)] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

html = open(html_path, encoding="utf-8").read()
html, n = re.subn(r"const OPTIMG = \{.*?\}; /\*OPTIMG\*/", lambda _: f"const OPTIMG = {json.dumps(imgs)}; /*OPTIMG*/", html, count=1, flags=re.S)
assert n == 1, "OPTIMG marker not found"
open(html_path, "w", encoding="utf-8").write(html)
print(f"embedded {len(imgs)} option images: {', '.join(imgs) or '(none)'}")
