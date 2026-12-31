#!/usr/bin/env python3
"""
check_page.py — 对产出物页面跑 SKILL.md 的可机检条文（反馈回路）

用法：
  python3 check_page.py PAGE.html|URL [--json] [--out dir]
PAGE 为本地 html 路径或 http(s) URL。用 Chromium 无头加载，读 computed style 与 DOM，输出违规清单。
退出码：0 无违规，1 有违规，2 页面没加载成功。

机检条文（对应 SKILL.md）：
  C1 4.20 文字对比度：每个有文字的元素对其实际底色 ≥4.5:1（正文/底色 7:1 只报告不判违规，角色脚本分不清）
  C2 4.20 非文本对比度：边框、开关轨道对面板 ≥3:1（只报告）
  C3 4.13 字号层级：h1 > h2 > h3，且名称类 label 不小于其描述
  C4 4.14 标题无注：h1/h2 的下一个兄弟若是短段落（≤60 字）且无控件 → 报告
  C5 4.15 语义去重：描述以对应名称开头，或含控件旁已显示的数值
  C6 0.26/4.16 控件绑定：role=button 且 aria-haspopup 或 aria-expanded（菜单触发器）有边框或填充 → 违规；role=switch 必须无 haspopup
  C7 0.18 同心：嵌套且都有圆角的容器，内层半径 ≈ max(0, 外层半径 − 内边距)，偏差 >2px 报告
  C8 对齐：同一容器内控件右边缘相差 >1px 报告
  C9 AI 味默认件（impeccable craft-floor 的禁用项里可机检的子集）：文字渐变、单侧色条、零偏移光晕阴影、emoji 当图标
判"报告"的条目不计入退出码，判"违规"的计入。脚本只看渲染结果，不看源码。
"""
import asyncio, json, os, sys

if hasattr(sys.stdout, "reconfigure"):
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass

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

JS = r"""
() => {
  const lum = c => { const [r,g,b] = c.map(v => { v/=255; return v<=.03928 ? v/12.92 : ((v+.055)/1.055)**2.4 }); return .2126*r+.7152*g+.0722*b; };
  const parse = s => { const m = s.match(/-?[\d.]+/g); if (!m || m.length<3) return null; const v = m.map(Number); return v.length===4 && v[3]===0 ? null : v.slice(0,3); };  // alpha 0 = 透明
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c) return c; } return [255,255,255]; };
  const ratio = (a,b) => { const [x,y] = [lum(a), lum(b)].sort((p,q)=>q-p); return (x+.05)/(y+.05); };
  const r = v => Math.round(v*100)/100;
  const vis = el => { const b = el.getBoundingClientRect(); return b.width>0 && b.height>0; };
  const out = { text: [], nontext: [], headings: [], titleNotes: [], dedup: [], controls: [], concentric: [], align: [], slop: [] };
  const all = [...document.querySelectorAll('body *')].filter(vis);
  const rgba = s => { const m = s.match(/-?[\d.]+/g); return m ? m.map(Number) : null; };
  // C1 文字
  for (const el of all) {
    if (el.children.length && ![...el.childNodes].some(n => n.nodeType===3 && n.textContent.trim())) continue;
    const txt = [...el.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim();
    if (!txt) continue;
    const cs = getComputedStyle(el), fg = parse(cs.color), bg = bgOf(el);
    const txt2 = txt;
    if ((/gradient/.test(cs.backgroundImage) && /(text|剪裁)/.test(cs.backgroundClip || cs.webkitBackgroundClip || '')) || (cs.color === 'rgba(0, 0, 0, 0)' || cs.color === 'transparent') && /gradient/.test(cs.backgroundImage)) out.slop.push({ rule: 'C9', what: '文字渐变', sel: el.tagName.toLowerCase(), txt: txt2.slice(0,20) });
    if (!fg) continue;
    const size = parseFloat(cs.fontSize), weight = +cs.fontWeight;
    out.text.push({ sel: el.tagName.toLowerCase() + (el.className && typeof el.className==='string' ? '.'+el.className.split(' ')[0] : ''), txt: txt.slice(0,20), ratio: r(ratio(fg,bg)), size, weight, color: cs.color });
    if (/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(txt) && el.closest('button,[role=button],[role=menuitem]') && txt.replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu,'').trim()==='') out.slop.push({ rule: 'C9', what: 'emoji 当图标', sel: el.tagName });
  }
  // C2 非文本
  for (const el of all) {
    const cs = getComputedStyle(el); const bg = bgOf(el);
    for (const side of ['Top','Right','Bottom','Left']) {
      if (parseFloat(cs['border'+side+'Width'])>1 && cs['border'+side+'Style']!=='none') {
        const bc = parse(cs['border'+side+'Color']); if (bc) out.nontext.push({ sel: el.tagName.toLowerCase()+'.'+(typeof el.className==='string'?el.className.split(' ')[0]:''), side, ratio: r(ratio(bc,bg)) });
      }
    }
    const bw = ['Top','Right','Bottom','Left'].map(s=>parseFloat(cs['border'+s+'Width'])).filter(Boolean);
    if (bw.length && bw.length<4 && Math.max(...bw)>=3) out.slop.push({ rule:'C9', what:'单侧色条', sel: el.tagName.toLowerCase()+'.'+(typeof el.className==='string'?el.className.split(' ')[0]:'') });
    const sh = cs.boxShadow; if (sh && sh!=='none') { const m = sh.match(/(-?[\d.]+px)\s+(-?[\d.]+px)\s+(-?[\d.]+px)\s+(-?[\d.]+px)/); if (m && parseFloat(m[1])===0 && parseFloat(m[2])===0 && parseFloat(m[3])>0) out.slop.push({ rule:'C9', what:'零偏移光晕阴影', sel: el.tagName.toLowerCase() }); }
  }
  // C3 字号层级
  for (const h of ['h1','h2','h3']) { const e = document.querySelector(h); if (e) out.headings.push({ tag: h, size: parseFloat(getComputedStyle(e).fontSize) }); }
  // C4 标题无注
  for (const h of document.querySelectorAll('h1,h2')) { const n = h.nextElementSibling; if (n && /^(P|DIV|SPAN)$/.test(n.tagName) && !n.querySelector('button,input,a') && n.innerText.trim().length>0 && n.innerText.trim().length<=60) out.titleNotes.push({ tag: h.tagName, note: n.innerText.trim().slice(0,30) }); }
  // C5 语义去重 + 控件
  for (const c of document.querySelectorAll('[role=button],[role=switch],[role=menuitemradio],button,input')) {
    const cs = getComputedStyle(c), tag = c.tagName.toLowerCase()+('.'+(typeof c.className==='string'?c.className.split(' ')[0]:''));
    const bordered = parseFloat(cs.borderTopWidth)>0 || parseFloat(cs.borderLeftWidth)>0;
    const parentBg = bgOf(c.parentElement||c); const own = parse(cs.backgroundColor);
    const filled = own && r(ratio(own,parentBg))!==1 && r(ratio(own,parentBg))>1.02;
    if (c.getAttribute('aria-haspopup') || c.hasAttribute('aria-expanded') || c.getAttribute('role')==='menuitemradio') {
      if (bordered || filled) out.controls.push({ rule:'C6', what:'选择或开关类控件带边框/填充（0.26）', sel: tag });
    }
    if (c.getAttribute('role')==='switch' && c.hasAttribute('aria-haspopup')) out.controls.push({ rule:'C6', what:'开关带 haspopup', sel: tag });
    // 描述：同容器内非控件文本
    const box = c.closest('li,div.row,tr,label,[role=group]') || c.parentElement; if (!box) continue;
    const val = (c.innerText||'').trim().split('\n')[0];
    for (const t of box.querySelectorAll('p,span,div')) {
      if (t.contains(c) || c.contains(t) || t.matches('.name,label,h3,h4,dt') || t.querySelector('.name,label,h3,h4,dt')) continue; const s = t.innerText && t.innerText.trim(); if (!s || s===val || t.querySelector('button,input,a')) continue;
      const label = (box.querySelector('.name,label,h3,h4,dt')||{}).innerText;
      if (label && s.startsWith(label.trim())) out.dedup.push({ rule:'C5', what:'描述以名称开头', txt: s.slice(0,20) });
      if (/^\d+(\.\d+)?$/.test(val) && new RegExp('(^|\\D)'+val+'(\\D|$)').test(s) && !new RegExp('(^|\\D)'+val+'0(\\D|$)').test(s)) out.dedup.push({ rule:'C5', what:'描述含控件旁已显示数值 '+val, txt: s.slice(0,20) });
      break;
    }
  }
  // C7 同心 + C8 对齐
  const rad = e => parseFloat(getComputedStyle(e).borderTopLeftRadius)||0;
  for (const p of all) {
    const rp = rad(p); if (rp<4) continue;
    const cs = getComputedStyle(p);
    const kids = [...p.children].filter(vis);
    for (const k of kids) { const rk = rad(k); if (rk<2) continue; const b = k.getBoundingClientRect(), pb = p.getBoundingClientRect();
      // 取穿过子元素上边的中线处的外层内边距（取四边内边距的对应边，子贴哪边算哪边）
      const pt = b.top-pb.top, pr = pb.right-b.right, pbm = pb.bottom-b.bottom, pl = b.left-pb.left;
      const pad = Math.min(pt,pr,pbm,pl); const expect = Math.max(0, rp-pad);
      if (Math.abs(rk-expect)>2) out.concentric.push({ sel: k.tagName.toLowerCase()+'.'+(typeof k.className==='string'?k.className.split(' ')[0]:''), parentR: rp, childR: rk, pad: r(pad), expect: r(expect) });
    }
    const ctrls = kids.filter(k=>k.querySelector('button,input,[role=switch],[role=button]'));
    if (ctrls.length>=2) { const xs = ctrls.map(k=>{ const c = k.querySelector('button,input,[role=switch],[role=button]'); return r(c.getBoundingClientRect().right); }); if (Math.max(...xs)-Math.min(...xs)>1) out.align.push({ parent: p.tagName.toLowerCase()+'.'+(typeof p.className==='string'?p.className.split(' ')[0]:''), rights: xs }); }
  }
  return out;
}
"""

async def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    as_json = "--json" in sys.argv
    page = a[0]
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_kwargs()); pg = await b.new_page(viewport={"width": 1100, "height": 900})
        try:
            await pg.goto(page if page.startswith("http") else "file://" + os.path.abspath(page), wait_until="load", timeout=30000)
        except Exception as e:
            print("页面没加载成功：" + str(e)[:200]); sys.exit(2)
        await pg.wait_for_timeout(600)
        d = await pg.evaluate(JS); await b.close()
    v = []
    for t in d["text"]:
        if t["ratio"] < 4.5: v.append(("C1", f"文字对比度 {t['ratio']}:1 <4.5  「{t['txt']}」 {t['sel']} color={t['color']}"))
    rep = [("C2", f"边框对面板 {n['ratio']}:1 {n['sel']} {n['side']}") for n in d["nontext"] if n["ratio"] < 3]
    H = {h["tag"]: h["size"] for h in d["headings"]}
    if "h1" in H and "h2" in H and H["h1"] <= H["h2"]: v.append(("C3", f"h1 {H['h1']}px 不大于 h2 {H['h2']}px"))
    if "h2" in H and "h3" in H and H["h2"] <= H["h3"]: v.append(("C3", f"h2 {H['h2']}px 不大于 h3 {H['h3']}px"))
    rep += [("C4", f"{n['tag']} 下一兄弟疑似说明行「{n['note']}」") for n in d["titleNotes"]]
    v += [(x["rule"], x["what"] + (f" 「{x.get('txt')}」" if x.get("txt") else "") + f" {x.get('sel','')}") for x in d["dedup"] + d["controls"] + d["slop"]]
    rep += [("C7", f"同心：{c['sel']} 外 R{c['parentR']} 内 R{c['childR']} 间距 {c['pad']} 期望 {c['expect']}") for c in d["concentric"]]
    rep += [("C8", f"控件右边缘不齐 {al['rights']} in {al['parent']}") for al in d["align"]]
    v = sorted(set(v)); rep = sorted(set(rep))
    low7 = [t for t in d["text"] if 4.5 <= t["ratio"] < 7]
    scanned = f"扫描：文字元素 {len(d['text'])}，带边框元素边 {len(d['nontext'])}，标题 {len(d['headings'])}，对比度在 4.5 到 7 之间的文字 {len(low7)} 条（C1 正文 7:1 分不清角色，只计数）"
    if as_json: print(json.dumps({"violations": v, "report": rep, "scanned": scanned, "raw_text": d["text"]}, ensure_ascii=False))
    else:
        print(scanned)
        print("违规：" if v else "违规：无"); [print(f"  {r} {m}") for r, m in v]
        print("报告（不计入退出码）："); [print(f"  {r} {m}") for r, m in rep] or print("  无")
    sys.exit(1 if v else 0)

if __name__ == "__main__":
    try: asyncio.run(main())
    except ModuleNotFoundError as e: sys.exit(f"缺依赖：{e.name}。pip install playwright && playwright install chromium")
