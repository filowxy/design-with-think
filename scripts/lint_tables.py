#!/usr/bin/env python3
"""
lint_tables.py — 校验 SKILL.md 要求的表格（拆解表、决定清单、适配表）

用法：
  python3 lint_tables.py FILE.md [FILE.md ...]      # 违规逐条打印（行号、规则、内容），有违规退出码 1
  python3 lint_tables.py FILE.md --json            # 同上，JSON 输出
只读，不改文件。依赖：无。

规则（括号内为对应条文）：
  R1 列数   每行单元格数 = 表头单元格数（2.6、5.2）
  R2 品评词 表格任一单元格出现品评词或氛围词（2.9、5.5）
  R3 统计依据 理由列出现统计依据词（0.10）
  R4 等级   拆解表的度量值单元格 must 标度量等级（2.10、2.12）
  R5 绑定   含"值域="的行 must 含"控件="，反之亦然（4.16）
  R6 空理由 决定清单理由列为空（3.4）
  R7 控件词 控件单元格出现不在 0.26 表内的形态词（0.26）
  R8 借鉴闭环 传入拆解表与决定清单两个文件时，拆解表"采用"行 must 在决定清单有带"参照="的同元素行（2.16）；examples/ 下的示例表不参与 R8
用法：python3 lint_tables.py 拆解表.md 决定清单.md   # 两文件同传才跑 R8
"""
import json, re, sys

if hasattr(sys.stdout, "reconfigure"):
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass

BAN_EVAL = ["好看", "难看", "高级感", "科技感", "清爽", "克制", "美观", "大气", "精致", "设计理念", "想表达", "整体感受", "氛围", "舒服", "和谐", "优雅", "漂亮"]
BAN_STAT = ["通常", "一般都", "大多数", "常见做法", "主流", "大家都", "习惯了", "惯例", "参照物如此", "它就这样做"]
LEVELS = ["已测", "已量", "估", "未测", "未量", "信息不足"]
ALLOWED_CONTROLS = ["开关", "菜单", "触发器", "滑杆", "按钮", "值文字", "箭头", "键帽"]
BANNED_CONTROL = ["分段控件", "胶囊按钮组", "选项卡", "步进器", "下拉框", "芯片", "chip", "segmented", "stepper"]

def tables(lines):
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            start = i; header = cells(lines[i]); i += 2; rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append((i + 1, cells(lines[i]))); i += 1
            yield start + 1, header, rows
        else:
            i += 1

def cells(line):
    s = line.strip().strip("|"); return [c.strip() for c in s.split("|")]

def lint(text):
    out = []; lines = text.splitlines()
    for hl, header, rows in tables(lines):
        H = [h.replace(" ", "") for h in header]
        kind = "拆解表" if "度量值" in H and "处置" in H else ("决定清单" if "决定" in H and "理由" in H else "表")
        col = {h: n for n, h in enumerate(H)}
        for ln, r in rows:
            if len(r) != len(header): out.append((ln, "R1", f"{kind} 列数 {len(r)}≠{len(header)}")); continue
            joined = " ".join(r)
            for w in BAN_EVAL:
                if w in joined: out.append((ln, "R2", f"品评词「{w}」"))
            if kind == "拆解表":
                c = r[col["度量值"]]
                if not any(l in c for l in LEVELS): out.append((ln, "R4", "度量值未标等级"))
            if kind == "决定清单":
                reason = r[col["理由"]]
                if not reason: out.append((ln, "R6", "理由为空"))
                for w in BAN_STAT:
                    if w in reason: out.append((ln, "R3", f"统计依据「{w}」"))
                if ("值域=" in joined) != ("控件=" in joined): out.append((ln, "R5", "值域与控件 must 同写"))
                for w in BANNED_CONTROL:
                    if w.lower() in joined.lower(): out.append((ln, "R7", f"表外控件形态「{w}」"))
    return out

def adoption(split, dec):
    """R8 借鉴闭环（2.16）：拆解表的采用行，must 在决定清单有同元素行且带 参照= 标记"""
    out = []; adopted = []
    for hl, header, rows in tables(split.splitlines()):
        H = [h.replace(" ", "") for h in header]
        if "处置" in H and "度量值" in H:
            for ln, r in rows:
                if len(r) == len(H) and "采用" in r[H.index("处置")]: adopted.append((ln, r[0]))
    if not adopted: return out
    dtxt = dec
    for ln, name in adopted:
        hit = [l for l in dtxt.splitlines() if l.lstrip().startswith("|") and name in l and "参照=" in l]
        if not hit: out.append((ln, "R8", f"「{name}」处置=采用，决定清单无带\"参照=\"的同元素行"))
    return out

def main():
    if "--json" in sys.argv: files = [f for f in sys.argv[1:] if f != "--json"]; as_json = True
    else: files = sys.argv[1:]; as_json = False
    allv = {}
    texts = {f: open(f, encoding="utf-8").read() for f in files}
    for f in files:
        v = lint(texts[f])
        for g in files:
            if g != f and 'examples' not in f and 'examples' not in g: v += adoption(texts[f], texts[g])
        allv[f] = v
        if not as_json:
            for ln, rule, msg in v: print(f"{f}:{ln} {rule} {msg}")
            scanned = sum(len(rows) for _, _, rows in tables(texts[f].splitlines()))
            print(f"{f}: " + (f"扫描 {scanned} 行，无违规" if not v else ""))
    if as_json: print(json.dumps(allv, ensure_ascii=False))
    sys.exit(1 if any(allv.values()) else 0)

if __name__ == "__main__": main()
