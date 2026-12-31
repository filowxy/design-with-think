#!/usr/bin/env python3
"""
measure.py — 参照物度量脚本（skill 2.10 的二等与一等来源）

每个子命令输出 JSON，值带 level 字段：1=计算样式（page），2=脚本量像素（其余）。
坐标以图像左上为原点，单位像素。

用法：
  python3 measure.py colors  IMG x,y,w,h [x,y,w,h ...]      # 每个框：底色(众数)、最亮像素(文字色)、两者对比度
  python3 measure.py colors  IMG --dominant 10               # 全图主色 top-N（中位切分量化，带面积占比）
  python3 measure.py text    IMG x,y,w,h [x,y,w,h ...]      # 每个框：笔画高、宽（阈值 --thr，默认 0.08；低对比文字用小值）
  python3 measure.py radius  IMG x,y,w,h [--tol 12]         # 框内底色=众数，沿顶边逐行找最左同色像素，得圆角半径
  python3 measure.py contrast "#1a1b1d #d1d3db" [...]        # 两两一组，WCAG 对比度与 AA/AAA 判定
  python3 measure.py page    URL [--selector ".settings"] [--out dir]  # 计算样式摘要（playwright），可截图
依赖：colors/text/radius 需 Pillow；page 需 playwright。
"""
import argparse, colorsys, json, os, sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass

def lum(rgb):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def contrast(a, b):
    x, y = sorted([lum(a), lum(b)])
    return (y + 0.05) / (x + 0.05)

def hx(p): return "#{:02x}{:02x}{:02x}".format(*p[:3])

def hsl(p):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in p[:3]))
    return "hsl({:.0f} {:.0f}% {:.0f}%)".format(h * 360, s * 100, l * 100)

def parse_hex(s):
    s = s.lstrip("#"); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

def load(path):
    from PIL import Image
    return Image.open(path).convert("RGB")

def boxes(vals): return [tuple(int(v) for v in b.split(",")) for b in vals]

def crop(im, b):
    x, y, w, h = b; return im.crop((x, y, x + w, y + h))

def cmd_colors(a):
    im = load(a.image); out = {"level": 2, "method": "PIL 众数取底色；离底色亮度最远的像素取文字色", "image": a.image, "size": im.size, "boxes": []}
    for b in boxes(a.boxes):
        px = list(crop(im, b).getdata())
        bg = Counter(px).most_common(1)[0][0]; L0 = lum(bg)
        fg = max(px, key=lambda p: abs(lum(p) - L0))   # 离底色最远的像素=文字色（深浅主题通用）
        out["boxes"].append({"box": b, "bg": hx(bg), "bg_hsl": hsl(bg), "fg": hx(fg), "fg_hsl": hsl(fg), "contrast": round(contrast(fg, bg), 2)})
    if a.dominant:
        q = im.resize((400, int(400 * im.size[1] / im.size[0]))).quantize(colors=a.dominant)
        pal = q.getpalette(); n = q.size[0] * q.size[1]
        out["dominant"] = [{"hex": "#{:02x}{:02x}{:02x}".format(*pal[idx * 3:idx * 3 + 3]), "pct": round(cnt * 100 / n, 1)} for idx, cnt in sorted(Counter(q.getdata()).items(), key=lambda t: -t[1])]
    print(json.dumps(out, ensure_ascii=False))

def cmd_text(a):
    im = load(a.image); out = {"level": 2, "method": "行/列扫描：与底色亮度差 > thr 的像素算笔画", "thr": a.thr, "boxes": []}
    for b in boxes(a.boxes):
        px = crop(im, b); w, h = px.size
        bg = Counter(px.getdata()).most_common(1)[0][0]; L = lum(bg)
        rows = [y for y in range(h) if any(abs(lum(px.getpixel((x, y))) - L) > a.thr for x in range(w))]
        cols = [x for x in range(w) if any(abs(lum(px.getpixel((x, y))) - L) > a.thr for y in range(h))]
        r = {"box": b, "bg": hx(bg)}
        if rows and cols:
            r.update(top=rows[0] + b[1], bottom=rows[-1] + b[1], stroke_h=rows[-1] - rows[0] + 1, left=cols[0] + b[0], right=cols[-1] + b[0], ink_w=cols[-1] - cols[0] + 1)
        else:
            r.update(stroke_h=None, note="未检出笔画：框内无与底色差超阈值的像素，查坐标或 --thr")
        out["boxes"].append(r)
    print(json.dumps(out, ensure_ascii=False))

def cmd_radius(a):
    im = load(a.image); out = {"level": 2, "boxes": []}
    for b in boxes(a.boxes):
        x, y, w, h = b
        fill = Counter(crop(im, (x + w // 4, y + h // 4, w // 2, h // 2)).getdata()).most_common(1)[0][0]
        def match(p): return sum(abs(c - d) for c, d in zip(p, fill)) <= a.tol
        edges = []
        for dy in range(0, min(60, h)):
            xs = [x0 for x0 in range(x - 5, x + w // 2) if 0 <= x0 < im.size[0] and y + dy < im.size[1] and match(im.getpixel((x0, y + dy)))]
            if not xs: break
            edges.append(xs[0])
        if len(edges) < 3:
            out["boxes"].append({"box": b, "fill": hx(fill), "radius": None, "note": "顶边未检出填充色，查坐标"}); continue
        base = min(edges); insets = [e - base for e in edges]
        r = sorted(insets[:3])[1]   # 顶三行内缩的中位数，抗锯齿噪声下误差约 ±3
        out["boxes"].append({"box": b, "fill": hx(fill), "fill_hsl": hsl(fill), "left_edge": base, "top_edge": y, "radius": r, "radius_err": "±3", "inset_rows": insets[:20]})
    print(json.dumps(out, ensure_ascii=False))

def cmd_contrast(a):
    out = {"level": 2, "method": "WCAG 相对亮度", "pairs": []}
    for i in range(0, len(a.pairs) - 1, 2):
        A, B = parse_hex(a.pairs[i]), parse_hex(a.pairs[i + 1]); r = contrast(A, B)
        out["pairs"].append({"fg": a.pairs[i], "bg": a.pairs[i + 1], "contrast": round(r, 2), "text_AA_4.5": r >= 4.5, "text_AAA_7": r >= 7, "nontext_3": r >= 3})
    print(json.dumps(out, ensure_ascii=False))

SEL_DEFAULT = ["body", "h1", "h2", "h3", "p", "button", "input", "select", "a", "label"]

def launch_kwargs():
    # Default: Playwright's bundled Chromium. When its download is unavailable,
    # point at an installed browser instead:
    #   PW_CHANNEL=chrome|msedge      PW_EXECUTABLE=/path/to/browser
    ch = os.environ.get("PW_CHANNEL")
    if ch:
        return {"channel": ch}
    exe = os.environ.get("PW_EXECUTABLE")
    if exe:
        return {"executable_path": exe}
    return {}

def cmd_page(a):
    import asyncio
    from playwright.async_api import async_playwright
    PROPS = ["fontFamily", "fontSize", "fontWeight", "lineHeight", "color", "backgroundColor", "borderRadius", "padding", "border", "height"]
    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(**launch_kwargs()); pg = await b.new_page(viewport={"width": 1440, "height": 900})
            await pg.goto(a.url, wait_until="load", timeout=45000); await pg.wait_for_timeout(1500)
            out = {"level": 1, "method": "computed style（Chromium 1440×900，load 后 1.5s）", "url": a.url, "elements": []}
            for sel in (a.selector.split(",") if a.selector else SEL_DEFAULT):
                loc = pg.locator(sel).first
                if not await loc.count(): continue
                out["elements"].append(await loc.evaluate("(e,props)=>{const s=getComputedStyle(e),r=e.getBoundingClientRect(),o={selector:e.tagName.toLowerCase(),bbox:[r.x,r.y,r.width,r.height].map(v=>Math.round(v)),text:(e.innerText||'').slice(0,40)};for(const p of props)o[p]=s[p];return o}", PROPS))
            if a.vars:
                out["cssVars"] = await pg.evaluate("()=>{const out={};for(const sh of document.styleSheets){let rules;try{rules=sh.cssRules}catch(e){continue}for(const r of rules){if(r.selectorText===':root'||r.selectorText==='html'){for(const p of r.style){if(p.startsWith('--'))out[p]=r.style.getPropertyValue(p).trim()}}}}return out}")
                out["cssVarCount"] = len(out["cssVars"])
            if a.out:
                await pg.screenshot(path=a.out + "/page.png", full_page=False)
            await b.close(); print(json.dumps(out, ensure_ascii=False))
    asyncio.run(run())

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("colors"); s.add_argument("image"); s.add_argument("boxes", nargs="*"); s.add_argument("--dominant", type=int); s.set_defaults(f=cmd_colors)
    s = sub.add_parser("text"); s.add_argument("image"); s.add_argument("boxes", nargs="+"); s.add_argument("--thr", type=float, default=0.08); s.set_defaults(f=cmd_text)
    s = sub.add_parser("radius"); s.add_argument("image"); s.add_argument("boxes", nargs="+"); s.add_argument("--tol", type=int, default=12); s.set_defaults(f=cmd_radius)
    s = sub.add_parser("contrast"); s.add_argument("pairs", nargs="+"); s.set_defaults(f=cmd_contrast)
    s = sub.add_parser("page"); s.add_argument("url"); s.add_argument("--selector"); s.add_argument("--vars", action="store_true"); s.add_argument("--out"); s.set_defaults(f=cmd_page)
    a = ap.parse_args(); a.f(a)

if __name__ == "__main__":
    try: main()
    except ModuleNotFoundError as e:
        sys.exit("缺依赖：{}。Pillow：pip install Pillow；playwright：pip install playwright && playwright install chromium".format(e.name))
