#!/usr/bin/env python3
"""
check_page.py - run SKILL.md's machine-checkable clauses against an artifact page

Usage:
  python3 check_page.py PAGE.html|URL [--json] [--out dir]
PAGE is a local html file or an http(s) URL. Loaded headless in Chromium; computed style and DOM are read, violations are printed.
Exit codes: 0 no violations, 1 violations, 2 the page failed to load.

Machine-checkable clauses (SKILL.md):
  C1 4.20 text contrast: every text element against its actual background >=4.5:1 (the 7:1 body target is counted, not enforced - the script cannot tell body from secondary text)
  C2 4.20 non-text contrast: borders and switch tracks against the surface >=3:1 (report only)
  C3 4.13 type hierarchy: h1 > h2 > h3
  C4 4.14 no notes under titles: a short paragraph (<=60 chars, no control) directly under h1/h2 -> report
  C5 4.15 semantic de-duplication: a description that starts with its name, or repeats a value already shown beside the control
  C6 0.26/4.16 control binding: a menu trigger (aria-haspopup / aria-expanded) with a border or fill -> violation; role=switch with haspopup -> violation
  C7 0.18 concentric: nested rounded containers, inner radius ~= max(0, outer radius - padding), off by >2px -> report
  C8 alignment: controls in one container whose right edges differ by >1px -> report
  C9 machine-checkable subset of impeccable's craft-floor refuse list: gradient text, one-sided color bar, zero-offset glow shadow, emoji used as an icon
"report" items do not affect the exit code; "violation" items do. The script reads the render only, never the source.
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
  const parse = s => { const m = s.match(/-?[\d.]+/g); if (!m || m.length<3) return null; const v = m.map(Number); return v.length===4 && v[3]===0 ? null : v.slice(0,3); };  // alpha 0 = transparent
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c) return c; } return [255,255,255]; };
  const ratio = (a,b) => { const [x,y] = [lum(a), lum(b)].sort((p,q)=>q-p); return (x+.05)/(y+.05); };
  const r = v => Math.round(v*100)/100;
  const vis = el => { const b = el.getBoundingClientRect(); return b.width>0 && b.height>0; };
  const out = { text: [], nontext: [], headings: [], titleNotes: [], dedup: [], controls: [], concentric: [], align: [], slop: [] };
  const all = [...document.querySelectorAll('body *')].filter(vis);
  // C1 text
  for (const el of all) {
    if (el.children.length && ![...el.childNodes].some(n => n.nodeType===3 && n.textContent.trim())) continue;
    const txt = [...el.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim();
    if (!txt) continue;
    const cs = getComputedStyle(el), fg = parse(cs.color), bg = bgOf(el);
    if ((/gradient/.test(cs.backgroundImage) && /(text|clip)/.test(cs.backgroundClip || cs.webkitBackgroundClip || '')) || (cs.color === 'rgba(0, 0, 0, 0)' || cs.color === 'transparent') && /gradient/.test(cs.backgroundImage)) out.slop.push({ rule: 'C9', what: 'gradient text', sel: el.tagName.toLowerCase(), txt: txt.slice(0,20) });
    if (!fg) continue;
    const size = parseFloat(cs.fontSize), weight = +cs.fontWeight;
    out.text.push({ sel: el.tagName.toLowerCase() + (el.className && typeof el.className==='string' ? '.'+el.className.split(' ')[0] : ''), txt: txt.slice(0,20), ratio: r(ratio(fg,bg)), size, weight, color: cs.color });
    if (/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(txt) && el.closest('button,[role=button],[role=menuitem]') && txt.replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu,'').trim()==='') out.slop.push({ rule: 'C9', what: 'emoji used as an icon', sel: el.tagName });
  }
  // C2 non-text
  for (const el of all) {
    const cs = getComputedStyle(el); const bg = bgOf(el);
    for (const side of ['Top','Right','Bottom','Left']) {
      if (parseFloat(cs['border'+side+'Width'])>1 && cs['border'+side+'Style']!=='none') {
        const bc = parse(cs['border'+side+'Color']); if (bc) out.nontext.push({ sel: el.tagName.toLowerCase()+'.'+(typeof el.className==='string'?el.className.split(' ')[0]:''), side, ratio: r(ratio(bc,bg)) });
      }
    }
    const bw = ['Top','Right','Bottom','Left'].map(s=>parseFloat(cs['border'+s+'Width'])).filter(Boolean);
    if (bw.length && bw.length<4 && Math.max(...bw)>=3) out.slop.push({ rule:'C9', what:'one-sided color bar', sel: el.tagName.toLowerCase()+'.'+(typeof el.className==='string'?el.className.split(' ')[0]:'') });
    const sh = cs.boxShadow; if (sh && sh!=='none') { const m = sh.match(/(-?[\d.]+px)\s+(-?[\d.]+px)\s+(-?[\d.]+px)\s+(-?[\d.]+px)/); if (m && parseFloat(m[1])===0 && parseFloat(m[2])===0 && parseFloat(m[3])>0) out.slop.push({ rule:'C9', what:'zero-offset glow shadow', sel: el.tagName.toLowerCase() }); }
  }
  // C3 type hierarchy
  for (const h of ['h1','h2','h3']) { const e = document.querySelector(h); if (e) out.headings.push({ tag: h, size: parseFloat(getComputedStyle(e).fontSize) }); }
  // C4 no notes under titles
  for (const h of document.querySelectorAll('h1,h2')) { const n = h.nextElementSibling; if (n && /^(P|DIV|SPAN)$/.test(n.tagName) && !n.querySelector('button,input,a') && n.innerText.trim().length>0 && n.innerText.trim().length<=60) out.titleNotes.push({ tag: h.tagName, note: n.innerText.trim().slice(0,30) }); }
  // C5 de-duplication + C6 control binding
  for (const c of document.querySelectorAll('[role=button],[role=switch],[role=menuitemradio],button,input')) {
    const cs = getComputedStyle(c), tag = c.tagName.toLowerCase()+('.'+(typeof c.className==='string'?c.className.split(' ')[0]:''));
    const bordered = parseFloat(cs.borderTopWidth)>0 || parseFloat(cs.borderLeftWidth)>0;
    const parentBg = bgOf(c.parentElement||c); const own = parse(cs.backgroundColor);
    const filled = own && r(ratio(own,parentBg))!==1 && r(ratio(own,parentBg))>1.02;
    if (c.getAttribute('aria-haspopup') || c.hasAttribute('aria-expanded') || c.getAttribute('role')==='menuitemradio') {
      if (bordered || filled) out.controls.push({ rule:'C6', what:'selection or switch control carries a border or fill (0.26)', sel: tag });
    }
    if (c.getAttribute('role')==='switch' && c.hasAttribute('aria-haspopup')) out.controls.push({ rule:'C6', what:'switch carries haspopup', sel: tag });
    // description: non-control text in the same container
    const box = c.closest('li,div.row,tr,label,[role=group]') || c.parentElement; if (!box) continue;
    const val = (c.innerText||'').trim().split('\n')[0];
    for (const t of box.querySelectorAll('p,span,div')) {
      if (t.contains(c) || c.contains(t) || t.matches('.name,label,h3,h4,dt') || t.querySelector('.name,label,h3,h4,dt')) continue; const s = t.innerText && t.innerText.trim(); if (!s || s===val || t.querySelector('button,input,a')) continue;
      const label = (box.querySelector('.name,label,h3,h4,dt')||{}).innerText;
      if (label && s.startsWith(label.trim())) out.dedup.push({ rule:'C5', what:'description starts with its name', txt: s.slice(0,20) });
      if (/^\d+(\.\d+)?$/.test(val) && new RegExp('(^|\\D)'+val+'(\\D|$)').test(s) && !new RegExp('(^|\\D)'+val+'0(\\D|$)').test(s)) out.dedup.push({ rule:'C5', what:'description repeats the value shown beside the control '+val, txt: s.slice(0,20) });
      break;
    }
  }
  // C7 concentric + C8 alignment
  const rad = e => parseFloat(getComputedStyle(e).borderTopLeftRadius)||0;
  for (const p of all) {
    const rp = rad(p); if (rp<4) continue;
    const kids = [...p.children].filter(vis);
    for (const k of kids) { const rk = rad(k); if (rk<2) continue; const b = k.getBoundingClientRect(), pb = p.getBoundingClientRect();
      // padding read at the child's edges: the side the child hugs decides which padding applies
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
            print("page failed to load: " + str(e)[:200]); sys.exit(2)
        await pg.wait_for_timeout(600)
        d = await pg.evaluate(JS); await b.close()
    v = []
    for t in d["text"]:
        if t["ratio"] < 4.5: v.append(("C1", f"text contrast {t['ratio']}:1 < 4.5  \"{t['txt']}\" {t['sel']} color={t['color']}"))
    rep = [("C2", f"border against surface {n['ratio']}:1 {n['sel']} {n['side']}") for n in d["nontext"] if n["ratio"] < 3]
    H = {h["tag"]: h["size"] for h in d["headings"]}
    if "h1" in H and "h2" in H and H["h1"] <= H["h2"]: v.append(("C3", f"h1 {H['h1']}px is not larger than h2 {H['h2']}px"))
    if "h2" in H and "h3" in H and H["h2"] <= H["h3"]: v.append(("C3", f"h2 {H['h2']}px is not larger than h3 {H['h3']}px"))
    rep += [("C4", f"{n['tag']} is followed by a suspected note \"{n['note']}\"") for n in d["titleNotes"]]
    v += [(x["rule"], x["what"] + (f" \"{x.get('txt')}\"" if x.get("txt") else "") + f" {x.get('sel','')}") for x in d["dedup"] + d["controls"] + d["slop"]]
    rep += [("C7", f"concentric: {c['sel']} outer R{c['parentR']} inner R{c['childR']} padding {c['pad']} expected {c['expect']}") for c in d["concentric"]]
    rep += [("C8", f"control right edges misaligned {al['rights']} in {al['parent']}") for al in d["align"]]
    v = sorted(set(v)); rep = sorted(set(rep))
    low7 = [t for t in d["text"] if 4.5 <= t["ratio"] < 7]
    scanned = f"scanned: {len(d['text'])} text elements, {len(d['nontext'])} bordered edges, {len(d['headings'])} headings, {len(low7)} text elements between 4.5 and 7 (C1 cannot tell body from secondary, so the 7:1 target is counted only)"
    if as_json: print(json.dumps({"violations": v, "report": rep, "scanned": scanned, "raw_text": d["text"]}, ensure_ascii=False))
    else:
        print(scanned)
        print("violations:" if v else "violations: none"); [print(f"  {r} {m}") for r, m in v]
        print("report (not counted in the exit code):"); [print(f"  {r} {m}") for r, m in rep] or print("  none")
    sys.exit(1 if v else 0)

if __name__ == "__main__":
    try: asyncio.run(main())
    except ModuleNotFoundError as e: sys.exit(f"missing dependency: {e.name}. pip install playwright && playwright install chromium")
