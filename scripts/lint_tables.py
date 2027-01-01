#!/usr/bin/env python3
"""
lint_tables.py - validate the tables SKILL.md requires (teardown table, decision list, adaptation)

Usage:
  python3 lint_tables.py FILE.md [FILE.md ...]      # print violations (line, rule, message); exit 1 if any
  python3 lint_tables.py FILE.md --json             # same, as JSON
  python3 lint_tables.py AUDIT.md --audit           # also run the audit-product rules (SKILL.md 1.9, references/audit-report.md)
  python3 lint_tables.py TEARDOWN.md DECISION.md    # both files: R8 runs as well
Read-only, never modifies a file. Dependencies: none.

Rules (clause in brackets):
  R1 columns      cell count per row = header cell count (2.6, 5.2)
  R2 taste        a taste or mood word in any cell (2.9, 5.5)
  R3 statistical  a statistical basis in the reason cell (0.10)
  R4 grade        a teardown measurement cell without a measurement grade (2.10, 2.12)
  R5 binding      "value type=" and "control=" must be written together (4.16)
  R6 empty reason a decision-list reason cell is empty (3.4)
  R7 control form a control form outside the 0.26 table (0.26)
  R8 borrowing    an "adopt" row in a teardown table must have a same-element decision-list row tagged "reference=" (2.16)
  R9 sections     --audit: a required audit section is missing (1.9)
  R10 table       --audit: an audit table is missing a required column (1.9)
  R11 declaration --audit: one of the four declaration lines is missing (0.30, 1.11)
  R12 consequence --audit: a pending item without a consequence of not deciding (0.32)
  R13 evidence    --audit: a grade outside measured/source/inferred, a coverage conclusion outside pass/fail/unverified, or a pass resting on inferred (0.31)
  R14 rerun       --audit: the rerun command is empty or a "suggested" placeholder (1.11)
  R15 terms       --audit: an update item's change verb outside add/modify/remove, or its evidence cell without a grade and a location (0.33)
"""
import json, re, sys

if hasattr(sys.stdout, "reconfigure"):
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass

# 0.11 taste words + 2.9 mood words; single words match on a word boundary
BAN_TASTE_WORDS = ["beautiful", "good-looking", "premium", "grand", "refined", "clean", "modern",
                   "comfortable", "harmonious", "professional", "textured", "high-class", "elegant",
                   "pretty", "gorgeous", "crisp", "restrained", "stunning", "polished"]
BAN_TASTE_PHRASES = ["premium feel", "tech feel", "design intent", "what it wants to say", "atmosphere", "vibe"]
# 0.10 statistical bases
BAN_STAT_WORDS = ["common", "convention", "mainstream", "norm", "typical", "industry standard"]
BAN_STAT_PHRASES = ["best practice", "common knowledge", "user habit", "users are used to", "general practice",
                    "universal symbol", "the reference does so", "that's how it works", "everyone does"]
# 2.10 measurement grades
LEVELS = ["computed", "measured", "estimated", "unmeasured", "insufficient"]
# 0.26 control forms
ALLOWED_CONTROLS = ["switch", "menu", "trigger", "slider", "button", "value text", "chevron", "key cap"]
BANNED_CONTROLS = ["segmented control", "segmented", "pill button group", "tabs", "tab bar", "stepper",
                   "dropdown", "chip", "combobox", "combo box", "select box"]


def norm(s):
    """Header/comparison normal form: lowercase, no spaces, hyphens, underscores, dots."""
    return re.sub(r"[\s\-_.]", "", s.strip().lower())


def cells(line):
    s = line.strip().strip("|")
    return [c.strip() for c in s.split("|")]


def tables(lines):
    """Yield (header line number, header cells, [(line number, row cells)]) for every markdown table."""
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            header = cells(lines[i]); start = i + 1; i += 2; rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append((i + 1, cells(lines[i]))); i += 1
            yield start, header, rows
        else:
            i += 1


def has_word(text, word):
    return re.search(r"(?<![\w-])" + re.escape(word) + r"(?![\w-])", text.lower()) is not None


def hits(text, words, phrases):
    out = [w for w in words if has_word(text, w)]
    low = text.lower()
    out += [p for p in phrases if p in low]
    return out


def lint(text):
    out = []; lines = text.splitlines()
    for _, header, rows in tables(lines):
        H = [norm(h) for h in header]
        if "measurements" in H and "disposition" in H:
            kind = "teardown"
        elif "decision" in H and "reason" in H:
            kind = "decision"
        else:
            kind = "other"
        col = {h: n for n, h in enumerate(H)}
        for ln, r in rows:
            if len(r) != len(header):
                out.append((ln, "R1", f"{kind}: {len(r)} cells vs {len(header)} header cells")); continue
            joined = " ".join(r)
            for w in hits(joined, BAN_TASTE_WORDS, BAN_TASTE_PHRASES):
                out.append((ln, "R2", f"taste or mood word \"{w}\""))
            if kind == "teardown":
                cell = r[col["measurements"]]
                if not any(has_word(cell, l) for l in LEVELS):
                    out.append((ln, "R4", "measurement cell carries no grade word"))
            if kind == "decision":
                reason = r[col["reason"]]
                if not reason:
                    out.append((ln, "R6", "reason cell is empty"))
                for w in hits(reason, BAN_STAT_WORDS, BAN_STAT_PHRASES):
                    out.append((ln, "R3", f"statistical basis \"{w}\""))
                if ("value type=" in joined.lower()) != ("control=" in joined.lower()):
                    out.append((ln, "R5", "value type= and control= must be written together"))
                for w in BANNED_CONTROLS:
                    if has_word(joined, w):
                        out.append((ln, "R7", f"control form outside the 0.26 table \"{w}\""))
    return out


def adoption(split, dec):
    """R8 (2.16): an 'adopt' row must have a same-element decision-list row tagged reference=."""
    out = []; adopted = []
    for _, header, rows in tables(split.splitlines()):
        H = [norm(h) for h in header]
        if "disposition" in H and "measurements" in H:
            for ln, r in rows:
                if len(r) == len(H) and "adopt" in r[H.index("disposition")].lower():
                    adopted.append((ln, r[0]))
    for ln, name in adopted:
        hit = [l for l in dec.splitlines()
               if l.lstrip().startswith("|") and name in l and "reference=" in l.replace(" ", "").lower()]
        if not hit:
            out.append((ln, "R8", f"\"{name}\" is adopted but has no decision-list row tagged \"reference=\""))
    return out


# (heading prefix, [required header columns] per table expected in that section, in document order)
AUDIT_SECTIONS = [
    ("audit declaration", []),
    ("core sentence", []),
    ("principles", []),
    ("walkthrough", []),
    ("reason-less elements", [["element", "rebuild attempt", "disposition"]]),
    ("decision list", [["element", "decision", "reason"]]),
    ("design language", [["term", "where used", "defined in design md"],
                         ["id", "term or entry", "what design md says", "what the code or artifact does", "change"]]),
    ("pending items", [["id", "pending item", "options", "consequence of not deciding", "decider"]]),
    ("coverage", [["object", "conclusion", "grade", "evidence"]]),
    ("omissions", [["object", "why uncovered", "how to re-measure"]]),
    ("state coverage", [["dimension", "conclusion", "evidence"]]),
    ("verification gaps", [["gap", "substitute evidence", "rerun command", "pass condition"]]),
]
DECLARATION = ["design language:", "machine check:", "samples:", "not measured:"]
GRADES = ["measured", "source", "inferred"]
COVERAGE_CONCLUSIONS = ["pass", "fail", "unverified"]
STATE_CONCLUSIONS = ["covered", "not covered", "not applicable"]
CHANGES = ["add", "modify", "remove"]
EMPTY = ["", "none", "-", "\u2014", "tbd", "n/a", "unknown"]


def audit(text):
    """Audit-product rules (1.9, 0.30-0.33, 1.11): sections, tables, declaration, consequences, evidence, update items, rerun."""
    out = []; lines = text.splitlines()
    heads = [(i, norm(l[3:])) for i, l in enumerate(lines) if l.startswith("## ")]
    allt = list(tables(lines))
    for label, wanted in AUDIT_SECTIONS:
        key = norm(label)
        hit = [i for i, t in heads if t.startswith(key)]
        if not hit:
            out.append((1, "R9", f"missing section \"{label}\"")); continue
        i = hit[0]
        if not wanted: continue
        end = min([k for k, _ in heads if k > i] or [len(lines)])
        cand = [(hl, h, r) for hl, h, r in allt if i < hl - 1 < end]
        if not cand:
            out.append((i + 1, "R10", f"section \"{label}\" holds no table")); continue
        for n, cols in enumerate(wanted):
            if n >= len(cand):
                out.append((i + 1, "R10", f"section \"{label}\" is missing a table for {' | '.join(cols)}")); continue
            _, header, rows = cand[n]
            H = [norm(h) for h in header]
            req = [norm(c) for c in cols]
            miss = [c for c in req if c not in H]
            if miss:
                out.append((i + 1, "R10", f"\"{label}\" table header is missing \"{' / '.join(cols)}\"")); continue
            ci = {c: H.index(c) for c in req}
            for ln, r in rows:
                if len(r) != len(H): continue
                if label == "pending items" and r[ci[norm("consequence of not deciding")]].strip().lower() in EMPTY:
                    out.append((ln, "R12", "pending item has no consequence of not deciding"))
                if label == "coverage":
                    g = r[ci[norm("grade")]].strip().lower(); c = r[ci[norm("conclusion")]].strip().lower()
                    if g not in GRADES:
                        out.append((ln, "R13", f"grade \"{g}\" is not measured/source/inferred"))
                    if not any(c == x or c.startswith(x + " (") for x in COVERAGE_CONCLUSIONS):
                        out.append((ln, "R13", f"conclusion \"{c}\" is not pass/fail/unverified"))
                    if g == "inferred" and c.startswith("pass"):
                        out.append((ln, "R13", "a pass conclusion must not rest on inferred evidence"))
                if label == "state coverage":
                    c = r[ci[norm("conclusion")]].strip().lower()
                    if c not in STATE_CONCLUSIONS:
                        out.append((ln, "R13", f"conclusion \"{c}\" is not covered/not covered/not applicable"))
                if label == "verification gaps":
                    cmd = r[ci[norm("rerun command")]].strip()
                    if cmd.lower() in EMPTY or "suggest" in cmd.lower():
                        out.append((ln, "R14", "rerun command must be executable, not a suggestion"))
                if label == "design language" and n == 1:
                    chg = r[ci["change"]].strip().lower()
                    ev = r[ci[norm("what the code or artifact does")]]
                    if chg not in CHANGES:
                        out.append((ln, "R15", f"change \"{chg}\" is not add/modify/remove"))
                    if not any(has_word(ev, g) for g in GRADES):
                        out.append((ln, "R15", "update item carries no evidence grade"))
                    if not re.search(r"[:\w.]\.\w+|:\d+|line \d+", ev):
                        out.append((ln, "R15", "update item gives no location (file, selector or line)"))
    low = text.lower()
    for k in DECLARATION:
        if k not in low:
            out.append((1, "R11", f"audit declaration is missing \"{k}\""))
    return out


def main():
    argv = [a for a in sys.argv[1:] if a != "--json"]
    as_json = "--json" in sys.argv
    as_audit = "--audit" in argv
    files = [f for f in argv if f != "--audit"]
    allv = {}
    texts = {f: open(f, encoding="utf-8").read() for f in files}
    for f in files:
        v = lint(texts[f])
        if as_audit:
            v += audit(texts[f])
        for g in files:
            if g != f and "examples" not in f and "examples" not in g:
                v += adoption(texts[f], texts[g])
        allv[f] = v
        if not as_json:
            for ln, rule, msg in v:
                print(f"{f}:{ln} {rule} {msg}")
            scanned = sum(len(rows) for _, _, rows in tables(texts[f].splitlines()))
            print(f"{f}: " + (f"scanned {scanned} rows, no violations" if not v else ""))
    if as_json:
        print(json.dumps(allv, ensure_ascii=False))
    sys.exit(1 if any(allv.values()) else 0)


if __name__ == "__main__":
    main()
