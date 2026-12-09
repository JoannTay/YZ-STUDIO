"""把 image/ 里的 PNG / JPEG 生成同名 .webp（网页实际加载的是 .webp）。

以后换了任何图片（例如新的价格表 image/price/01-wangzhe.png），
在仓库根目录运行一次：

    py -3 _tools/make-webp.py

它只会重做「PNG 比 WebP 新」或「还没有 WebP」的图片。原 PNG 保留不删
（分享预览 og:image 和结构化数据还在用 PNG）。
"""
import os
import sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "image")

# 诚信图截图原图 1080 宽，网页上最多显示约 360 宽，缩到 720 足够清楚
PROOF = {f"{i:02d}.png" for i in range(1, 11)}


def settings(rel):
    name = os.path.basename(rel)
    if rel.startswith("price" + os.sep):
        return None, 88          # 价格表：保持原尺寸，质量高一点保证字清楚
    if name in PROOF:
        return 720, 78
    if name.startswith("android-"):
        return None, 84
    return None, 82


def main():
    force = "--force" in sys.argv
    done = 0
    for root, _, files in os.walk(ROOT):
        for f in files:
            if not f.lower().endswith((".png", ".jpg", ".jpeg")):
                continue
            src = os.path.join(root, f)
            dst = os.path.splitext(src)[0] + ".webp"
            if not force and os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
                continue
            rel = os.path.relpath(src, ROOT)
            max_w, q = settings(rel)
            im = Image.open(src)
            im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
            if max_w and im.width > max_w:
                im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
            im.save(dst, "WEBP", quality=q, method=6)
            print(f"{rel:32} {os.path.getsize(src)//1024:>5} KB -> {os.path.getsize(dst)//1024:>4} KB  {im.size}")
            done += 1
    print(f"完成，生成 {done} 张 WebP。")


if __name__ == "__main__":
    main()
