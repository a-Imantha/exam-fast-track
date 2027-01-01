#!/usr/bin/env python3
"""Check a course file and turn it into two study pages.

  python3 build.py WORK_FOLDER                  check, then write study-guide.html and fast-track.html
  python3 build.py WORK_FOLDER --check          only check
  python3 build.py WORK_FOLDER --out DIR        write the pages somewhere else
  python3 build.py WORK_FOLDER --guide-url URL --fast-url URL    links between two hosted pages
  python3 build.py WORK_FOLDER --linked         both pages go into one folder of a website

WORK_FOLDER holds one or more .md files. They are joined in name order. Files that
start with "_" are notes and are skipped. Python 3.8+, no packages to install.
"""
import argparse, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "..", "assets", "page.html")
DIAGRAMS = ["flow", "steps", "loop", "scale", "split", "bars", "versus", "timeline", "pyramid",
            "stairs", "balance", "matrix", "hub", "layers", "curve"]
BOXES = ["def", "trap", "remember", "example"]
OTHER = ["check", "card", "mcq", "open", "svg", "scene"]
HEAD = {"title", "course", "lang", "dir", "hours", "exam", "missing", "scene", "idea", "line", "source",
        "notice", "fasttime", "label", "credit"}
PART = {"place", "label", "icon", "minutes", "from", "story", "asks", "words", "type"}
SEC = {"cue", "short"}
OPT = re.compile(r"^(caption|center|x|y|up|down|unit|max|ticks|alt):\s*(.*)$")
META = re.compile(r"^([a-z]+):\s*(.*)$")
BODY = set("""brain head eyes eye ear nose mouth teeth throat neck thyroid shoulder lungs lung chest heart liver
stomach kidneys kidney pancreas spine gut belly bladder womb hip arm elbow hand hands blood skin bone thigh muscle
muscles leg knee shin foot feet toe toes""".split())
HOUSE = set("chimney attic roof bedroom bathroom living livingroom kitchen hall door cellar basement garden".split())


def natural(s):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", s)]


def read(path):
    """Return [(file name, line number, text)] for every line."""
    if os.path.isdir(path):
        names = sorted((n for n in os.listdir(path) if n.endswith(".md") and not n.startswith(("_", "."))
                        and n.lower() != "readme.md"), key=natural)
        files = [os.path.join(path, n) for n in names]
    else:
        files = [path]
    if not files:
        sys.exit("No .md files found in " + path)
    out = []
    for f in files:
        with open(f, encoding="utf-8-sig") as h:
            text = h.read().replace("\r\n", "\n")
        out += [(os.path.basename(f), n, l) for n, l in enumerate(text.split("\n"), 1)] + [(os.path.basename(f), 0, "")]
    return out


def plain(s):
    s = re.sub(r"\[\[[^\]]+\]\]", "", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"[*=`]|</?\w+>", "", s).strip()


def words(s):
    return len(re.findall(r"[^\W_]+(?:['’.,-][^\W_]+)*", plain(s)))


NUM = re.compile(r"\d+(?:[.,]\d+)*")


def numbers(s):
    return {n.replace(",", "") for n in NUM.findall(re.sub(r"\[\[[^\]]+\]\]", "", s))}


def check(lines):
    E, W = [], []
    err = lambda at, t: E.append("%s line %s: %s" % (at[0], at[1], t))
    warn = lambda t: W.append(t)
    # comments may span lines: blank them but keep the line count
    text = "\n".join(l for _, _, l in lines)
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    L = [(f, n, t) for (f, n, _), t in zip(lines, text.split("\n"))]
    C = dict(head={}, parts=[], mcq=[], open=[])
    i, n = 0, len(L)
    while i < n and not L[i][2].strip():
        i += 1
    if i < n and L[i][2].strip() == "---":
        i += 1
        while i < n and L[i][2].strip() != "---":
            m = META.match(L[i][2])
            if m:
                if m[1] not in HEAD:
                    err(L[i], 'unknown setting "%s". Allowed: %s' % (m[1], ", ".join(sorted(HEAD))))
                C["head"].setdefault(m[1], []).append(m[2].strip())
            elif L[i][2].strip() and not L[i][2].startswith((" ", "\t")):
                err(L[i], "settings at the top must look like  name: value")
            i += 1
        i += 1
    else:
        E.append("The first file must start with a settings block between two --- lines (title, hours, scene, exam).")
    part = sec = None
    in_code = False
    while i < n:
        at, s = L[i], L[i][2].strip()
        if s.startswith("```"):
            in_code = not in_code
            i += 1
            continue
        if in_code or not s:
            i += 1
            continue
        if s.startswith("# "):
            part = dict(t=s[2:].strip(), at=at, m={}, secs=[], cards=[], text=[], dg=[], check=0)
            C["parts"].append(part)
            sec = None
            i += 1
            while i < n and not L[i][2].strip():
                i += 1
            while i < n:
                m = META.match(L[i][2])
                if not m:
                    break
                if m[1] not in PART:
                    err(L[i], 'unknown line "%s:" under a part. Allowed: %s' % (m[1], ", ".join(sorted(PART))))
                part["m"][m[1]] = m[2].strip()
                i += 1
            continue
        if part is None:
            err(at, "text before the first part. A part starts with:  # Name of the part")
            part = dict(t="", at=at, m={}, secs=[], cards=[], text=[], dg=[], check=0)
            C["parts"].append(part)
        if re.match(r"^## ", s):
            sec = dict(t=s[3:].strip(), at=at, m={}, text=[])
            part["secs"].append(sec)
            i += 1
            while i < n:
                m = META.match(L[i][2])
                if not m:
                    break
                if m[1] not in SEC:
                    err(L[i], 'unknown line "%s:" under a section. Allowed: cue, short' % m[1])
                sec["m"][m[1]] = m[2].strip()
                i += 1
            continue
        if s.startswith(":::"):
            m = re.match(r"^:::\s*([\w-]+)\s*(.*)$", s)
            if not m:
                err(at, "a closing ::: with nothing open")
                i += 1
                continue
            kind, arg, body = m[1].lower(), m[2].strip(), []
            i += 1
            closed = False
            while i < n:
                t = L[i][2].strip()
                if t == ":::":
                    closed = True
                    i += 1
                    break
                if re.match(r"^:::\s*\w", t) or re.match(r"^##? ", t):
                    break
                body.append(L[i])
                i += 1
            if not closed:
                err(at, 'the block "%s" is never closed with :::' % kind)
            block(kind, arg, body, at, C, part, sec, err)
            continue
        if s.startswith("|"):
            rows = []
            while i < n and L[i][2].strip().startswith("|"):
                rows.append(L[i])
                i += 1
            cells = lambda r: len(re.split(r"(?<!\\)\|", re.sub(r"\|$", "", re.sub(r"^\|", "", r[2].strip()))))
            if len(rows) < 2 or not re.match(r"^[|\s:-]+$", rows[1][2].strip()):
                err(rows[0], "a table needs a line like |---|---| under its header")
            for r in rows[2:]:
                if cells(r) != cells(rows[0]):
                    err(r, "this table row has %d cells, the header has %d" % (cells(r), cells(rows[0])))
            for r in rows:
                keep(part, sec, r[2].replace("|", " "))
            continue
        keep(part, sec, s)
        if not re.match(r"^(?:[-•]|\d+[.)])\s", s) and words(s) > 75:
            warn("%s line %s: a paragraph of %d words. Split it or make it a list." % (at[0], at[1], words(s)))
        i += 1
    quality(C, E, W)
    return C, E, W


def keep(part, sec, s):
    part["text"].append(s)
    if sec is not None:
        sec["text"].append(s)


def strip_item(t):
    return re.sub(r"^[-•]\s+", "", t.strip())


def block(kind, arg, body, at, C, part, sec, err):
    T = [(b, b[2].strip()) for b in body if b[2].strip()]
    if kind in DIAGRAMS + ["svg"] and arg:
        if arg != "fast":
            err(at, 'write  ::: %s  or  ::: %s fast  (fast = also show it on the fast track page)' % (kind, kind))
        part["fast"] = part.get("fast", 0) + 1
    if kind in DIAGRAMS:
        part["dg"].append(kind)
        opt, items = {}, []
        for b, t in T:
            m = OPT.match(t)
            if m:
                opt[m[1]] = m[2]
            else:
                items.append((b, strip_item(t)))
            keep(part, sec, t)
        if not opt.get("caption"):
            err(at, "the %s diagram needs a  caption:  line that says what to notice" % kind)
        if kind in ("scale", "split", "bars", "timeline"):
            for b, t in items:
                if " = " not in t:
                    err(b, '%s lines look like:  value = Title: detail' % kind)
                elif kind in ("split", "bars") and not re.search(r"\d", t.split(" = ")[0]):
                    err(b, "%s needs a number before the = sign" % kind)
        if kind == "loop" and len(items) < 3:
            err(at, "a loop needs at least 3 steps")
        if kind == "matrix" and len(items) != 4:
            err(at, "a matrix needs exactly 4 lines: top left, top right, bottom left, bottom right")
        if kind == "versus" and not 2 <= len(items) <= 4:
            err(at, "versus needs 2 to 4 columns, one line each:  Name: point; point; point")
        if kind == "stairs" and not 2 <= len(items) <= 6:
            err(at, "stairs needs 2 to 6 steps")
        if kind == "balance" and not all(opt.get(k) for k in ("up", "down", "center")):
            err(at, "balance needs  center:,  up: Title: a; b  and  down: Title: c; d")
        if kind == "hub" and not opt.get("center"):
            err(at, "a hub needs a  center:  line")
        if kind == "curve":
            if not any(re.match(r"^line\s*[^=]*=\s*-?[\d.]+,-?[\d.]+\s+-?[\d.]+,-?[\d.]+", t) for _, t in items):
                err(at, "a curve needs  line = 0,0 10,20 20,35  (x,y pairs with spaces between them)")
            for b, t in items:
                if not re.match(r"^(line|mark|zone)\b", t):
                    err(b, "curve lines start with line, mark or zone")
        if kind != "balance" and not items:
            err(at, "the %s diagram is empty" % kind)
    elif kind in BOXES:
        if not T:
            err(at, "empty %s box" % kind)
        for _, t in T:
            keep(part, sec, t)
    elif kind == "check":
        q = sum(t.startswith("Q: ") for _, t in T)
        a = sum(t.startswith("A: ") for _, t in T)
        part["check"] += q
        if not q or q != a:
            err(at, "check needs pairs of  Q: question  and  A: answer")
    elif kind == "card":
        level = arg.split()[0].lower() if arg else ""
        if level not in ("must", "likely"):
            err(at, "write  ::: card must  or  ::: card likely")
        lines = [t for _, t in T]
        if len(lines) < 2:
            err(at, "a card needs a question on the first line and an answer below it")
            return
        part["cards"].append(dict(q=lines[0], a=lines[1:], lv=level, at=at))
    elif kind == "mcq":
        opts = [t for _, t in T if re.match(r"^[-*]\s", t)]
        right = [t for t in opts if t.startswith("*")]
        why = [t for _, t in T if t.lower().startswith("why:")]
        q = " ".join(t for _, t in T if not re.match(r"^[-*]\s", t) and not t.lower().startswith("why:"))
        if not 3 <= len(opts) <= 5:
            err(at, "a test question needs 3 to 5 options (lines that start with - or *)")
        if len(right) != 1:
            err(at, "a test question needs exactly one right answer, marked with * instead of -")
        if not why:
            err(at, "a test question needs a  why:  line that explains the right answer")
        if re.search(r"\b(option|answer) [A-E]\b", " ".join(why)):
            err(at, "do not name options by letter: the page mixes their order")
        C["mcq"].append(dict(q=q, o=opts, p=int(arg) if arg.isdigit() else len(C["parts"]), at=at))
    elif kind == "open":
        if len(T) < 3:
            err(at, "an open question needs the question and at least 2 points of the answer plan")
        C["open"].append(dict(q=T[0][1] if T else "", p=int(arg) if arg.isdigit() else len(C["parts"]), at=at))
    elif kind in ("svg", "scene"):
        raw = "\n".join(b[2] for b in body)
        if "<svg" not in raw or "viewBox" not in raw:
            err(at, "the %s block needs one <svg> with a viewBox" % kind)
        if re.search(r"<script|<foreignObject|\son\w+=|href=[\"'](?!#)", raw):
            err(at, "the %s block may not hold scripts, event handlers or outside links" % kind)
        if kind == "svg" and not any(t.startswith("caption:") for _, t in T):
            err(at, "the svg block needs a  caption:  line")
        part["dg"].append(kind)
    else:
        err(at, 'unknown block "%s". Use one of: %s' % (kind, ", ".join(DIAGRAMS + BOXES + OTHER)))


def quality(C, E, W):
    H, P = C["head"], [p for p in C["parts"] if p["m"].get("type") != "review"]
    one = lambda k, d="": H.get(k, [d])[0]
    if not one("title"):
        E.append("The settings block needs a  title:")
    if not P:
        E.append("No parts found. A part starts with:  # Name of the part")
        return
    for m in C["mcq"] + C["open"]:
        if not 1 <= m["p"] <= len(P):
            E.append("%s line %s: this question points to part %s, but there are %d parts. Write  ::: mcq 2  for part 2."
                     % (m["at"][0], m["at"][1], m["p"], len(P)))
    scene = one("scene", "road").lower()
    if scene not in ("road", "body", "house", "wheel", "none", "custom"):
        E.append('scene must be road, body, house, wheel, custom or none, not "%s"' % scene)
    names = BODY if scene == "body" else HOUSE if scene == "house" else None
    used = {}
    for k, p in enumerate(P, 1):
        place = re.sub(r"\s+", "", re.sub(r"^(the|a)\s+", "", p["m"].get("place", "").lower()))
        if names is not None:
            if place not in names:
                E.append('Part %d: place "%s" is not on the %s. Use one of: %s' % (k, p["m"].get("place", ""), scene, ", ".join(sorted(names))))
            elif place in used:
                W.append("Parts %d and %d share the place %s. Give each part its own place." % (used[place], k, place))
            used[place] = k
        if not p["m"].get("minutes", "").isdigit():
            E.append("Part %d needs  minutes:  with a whole number" % k)
        for key in ("story", "asks"):
            if p["secs"] and not p["m"].get(key):
                E.append("Part %d needs a  %s:  line" % (k, key))
        for s in p["secs"]:
            if not s["m"].get("cue"):
                E.append('%s line %s: the section "%s" needs a  cue:  line for the memory map' % (s["at"][0], s["at"][1], s["t"]))
            elif words(s["m"]["cue"]) > 16:
                W.append('The cue of "%s" has %d words. A cue is a hook of 12 words or fewer.' % (s["t"], words(s["m"]["cue"])))
        if p["secs"] and not p["dg"]:
            W.append('Part %d "%s" has no diagram.' % (k, p["t"]))
        if p["secs"] and p["check"] < 3:
            W.append('Part %d "%s" has %d check questions. Aim for 3 to 5.' % (k, p["t"], p["check"]))
        if p["cards"] and p["dg"] and p.get("fast", 0) != 1:
            W.append('Part %d "%s" shows %d diagrams on the fast track. Mark its single best one, like  ::: flow fast' % (k, p["t"], p.get("fast", 0)))
    cards = [c for p in P for c in p["cards"]]
    guide = sum(len(p["secs"]) for p in P)
    for key, rows in (("card", [c["q"] for c in cards]), ("test question", [m["q"] for m in C["mcq"]])):
        for q in {q for q in rows if rows.count(q) > 1}:
            E.append("Two %ss ask the same thing: %s" % (key, q))
    for c in cards:
        w = sum(words(a) for a in c["a"])
        if w > 85:
            W.append('The card "%s" has %d words. Keep a card under 70.' % (plain(c["q"]), w))
    if guide:
        for k, p in enumerate(P, 1):
            known = numbers(" ".join(p["text"]))
            for c in p["cards"]:
                lost = sorted(numbers(" ".join(c["a"])) - known - {"1", "2", "3"}, key=natural)
                if lost:
                    W.append('Card "%s": %s is on the card but not in part %d of the guide. Check it on the slide, then add it there.' % (plain(c["q"]), ", ".join(lost), k))
    must = sum(c["lv"] == "must" for c in cards)
    if cards and must > .7 * len(cards):
        W.append("%d of %d cards are Must know. If everything is a must, nothing is. Aim for about 6 in 10." % (must, len(cards)))
    if len(cards) > 45:
        W.append("%d cards. A fast track works best with 25 to 40." % len(cards))
    minutes = 10 + sum(int(p["m"].get("minutes") or 0) if (p["m"].get("minutes") or "0").isdigit() else 0 for p in C["parts"])
    total = sum(words(t) for p in C["parts"] for t in p["text"])
    if one("hours"):
        try:
            h = float(one("hours"))
            if guide and abs(minutes - h * 60) > h * 6:
                W.append("The parts add up to %d minutes with the 10 for the map, but hours: says %g (%d minutes)." % (minutes, h, h * 60))
            if guide and total > h * 1800:
                W.append("The guide has about %d words for %g hours. Cut it to %d or fewer. Long notes do not get read." % (total, h, h * 1700))
        except ValueError:
            E.append("hours: must be a number")
    elif guide:
        W.append("No  hours:  in the settings block, so the length cannot be checked.")
    dg = [d for p in P for d in p["dg"]]
    for d in set(dg):
        if len(dg) > 5 and dg.count(d) > .4 * len(dg):
            W.append("%d of %d diagrams are of the type %s. Pick the type that fits each idea." % (dg.count(d), len(dg), d))
    long_right = sum(len(plain(next((o for o in m["o"] if o[0] == "*"), ""))) > 1.25 * max([len(plain(o)) for o in m["o"] if o[0] != "*"] or [1]) for m in C["mcq"])
    if len(C["mcq"]) > 4 and long_right > .35 * len(C["mcq"]):
        W.append("In %d of %d test questions the right answer is clearly the longest. Readers will guess it. Even out the lengths." % (long_right, len(C["mcq"])))
    nosrc = [s["t"] for p in P for s in p["secs"] if "[[" not in " ".join(s["text"])]
    if nosrc:
        W.append("%d of %d sections have no slide number like [[L1:12]]: %s" % (len(nosrc), guide, "; ".join(nosrc[:6]) + ("; ..." if len(nosrc) > 6 else "")))
    C["sum"] = dict(parts=len(P), sections=guide, diagrams=len(dg), cards=len(cards), must=must, mcq=len(C["mcq"]),
                    open=len(C["open"]), words=total, minutes=minutes)


def write(lines, C, a):
    page = open(PAGE, encoding="utf-8").read()
    text = "\n".join(l for _, _, l in lines).strip()
    safe = text.replace("</", "<\\/").replace("<!--", "<\\!--")
    slot = '<script id="course" type="text/plain"></script>'
    assert page.count(slot) == 1, "page.html is damaged"
    title = html.escape(plain(C["head"]["title"][0]))
    lang = html.escape(C["head"].get("lang", ["en"])[0])
    os.makedirs(a.out, exist_ok=True)
    made = []
    for view, name, label, n in (("fast", "fast-track.html", "fast track", C["sum"]["cards"]),
                                 ("guide", "study-guide.html", "study guide", C["sum"]["sections"])):
        if not n:
            continue
        both = C["sum"]["cards"] and C["sum"]["sections"]
        opt = dict(view=view, fast=(a.fast_url or "fast-track.html") if both else "", guide=(a.guide_url or "study-guide.html") if both else "")
        if a.linked:
            opt["linked"] = True
        out = page.replace(slot, '<script id="course" type="text/plain">\n' + safe + "\n</script>", 1)
        out = out.replace('<script id="options" type="application/json">{}</script>',
                          '<script id="options" type="application/json">' + json.dumps(opt).replace("</", "<\\/") + "</script>", 1)
        out = out.replace("<title>Study pages</title>", "<title>%s · %s</title>" % (title, label), 1).replace('<html lang="en">', '<html lang="%s">' % lang, 1)
        path = os.path.join(a.out, name)
        with open(path, "w", encoding="utf-8") as h:
            h.write(out)
        made.append(path)
    return made


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("work")
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--fast-url", default="")
    ap.add_argument("--guide-url", default="")
    ap.add_argument("--linked", action="store_true")
    a = ap.parse_args()
    a.out = a.out or (a.work if os.path.isdir(a.work) else os.path.dirname(os.path.abspath(a.work)))
    lines = read(a.work)
    C, E, W = check(lines)
    for t in E:
        print("ERROR   " + t)
    for t in W:
        print("CHECK   " + t)
    if "sum" in C:
        s = C["sum"]
        print("\n%(parts)d parts, %(sections)d sections, %(diagrams)d diagrams, about %(words)d words, %(minutes)d minutes" % s)
        print("%(cards)d cards (%(must)d must know), %(mcq)d test questions, %(open)d open questions" % s)
    if E:
        print("\n%d error(s). Nothing was written. Fix them and run this again." % len(E))
        return 1
    if not a.check:
        for p in write(lines, C, a):
            print("Wrote " + p)
    if W:
        print("%d point(s) to look at. They do not stop the build, but each one makes the notes weaker." % len(W))
    return 0


if __name__ == "__main__":
    sys.exit(main())
