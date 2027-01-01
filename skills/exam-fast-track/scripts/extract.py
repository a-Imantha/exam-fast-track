#!/usr/bin/env python3
"""Turn a folder of lecture files into plain text with page numbers.

  python3 extract.py FOLDER --out WORK          read everything, write WORK/_material/
  python3 extract.py FOLDER --out WORK --pages L2:5,8-10      also save these pages as pictures

Writes:
  _material/inventory.md    every file, its pages and words, and the pages that are only pictures
  _material/emphasis.md     what the lecturer repeats or calls important: a first hint for likely questions
  _material/L1.txt ...      the text, with a line like  === L1:12 ===  before each page or slide
  _material/pictures/       pages that are mostly pictures, one by one and nine to a sheet

Reads .pdf .pptx .docx .txt .md .html and pictures. Python 3.8+. PDF text needs one of: pdftotext,
PyMuPDF or pypdf. Without them the script says so, and you read the PDF with your own tools.
If tesseract is installed it also reads the text inside pictures. If LibreOffice is installed it
also reads old files such as .ppt and .doc.
"""
import argparse, collections, hashlib, html, os, re, shutil, struct, subprocess, sys, tempfile, zipfile, zlib
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
TEXT = {A + "t", "{http://schemas.openxmlformats.org/officeDocument/2006/math}t"}
PICTURES = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".heic", ".bmp", ".tif", ".tiff")
OLD = {".ppt": "pptx", ".pps": "pptx", ".odp": "pptx", ".doc": "docx", ".odt": "docx", ".rtf": "docx"}
OUTLINE = re.compile(r"^\W*(?:\d+\W+)?(?:outline|agenda|contents?|table of contents|overview|index|indice|sommario|inhalt|plan)\b", re.I)
FEW = 25  # a page with fewer words than this probably holds its content in a picture
HINTS = re.compile(r"""take[- ]?home|key (?:point|message|concept)|summary|summari[sz]|in short|conclusion|remember|important|
    \bexam\b|exam question|learning (?:goal|objective|outcome)|recap|must know|to sum up|
    riassunto|conclusioni|importante|esame|ricorda|resumen|conclusi[oó]n|examen|recuerd|résumé|à retenir|examen|
    zusammenfassung|merke|prüfung|wichtig|resumo|prova""", re.I | re.X)


def natural(s):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", s)]


def run(cmd):
    try:
        return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=600).stdout
    except (OSError, subprocess.TimeoutExpired):
        return b""


def xml(z, name):
    data = z.read(name)
    if b"<!DOCTYPE" in data[:2000] or b"<!ENTITY" in data[:5000]:
        raise ValueError("unsafe XML")
    return ET.fromstring(data)


def pdf(path):
    if shutil.which("pdftotext"):
        t = run(["pdftotext", "-layout", "-enc", "UTF-8", path, "-"]).decode("utf-8", "replace")
        if t:
            pages = t.split("\f")
            return pages[:-1] if len(pages) > 1 and not pages[-1].strip() else pages
    try:
        import fitz
        with fitz.open(path) as d:
            return [p.get_text() for p in d]
    except Exception:
        pass
    try:
        from pypdf import PdfReader
        return [p.extract_text() or "" for p in PdfReader(path).pages]
    except Exception:
        return None


def para(p):
    return "".join(t.text or "" for t in p.iter() if t.tag in TEXT).strip()


def shape_text(root):
    out, done = [], set()
    for tr in root.iter(A + "tr"):
        cells = []
        for tc in tr.findall(A + "tc"):
            ps = list(tc.iter(A + "p"))
            done.update(map(id, ps))
            cells.append(" ".join(filter(None, map(para, ps))))
        out.append((id(tr), "| " + " | ".join(cells) + " |"))
    rows = dict(out)
    text = []
    for e in root.iter():
        if e.tag == A + "tr":
            text.append(rows[id(e)])
        elif e.tag == A + "p" and id(e) not in done:
            t = para(e)
            if t:
                text.append(t)
    return "\n".join(text)


def rels(z, name):
    f = os.path.dirname(name) + "/_rels/" + os.path.basename(name) + ".rels"
    if f not in z.namelist():
        return {}
    base = os.path.dirname(name)
    return {r.get("Id"): (r.get("Type", "").rsplit("/", 1)[-1], os.path.normpath(os.path.join(base, r.get("Target", ""))).replace("\\", "/").lstrip("/"))
            for r in xml(z, f) if r.get("TargetMode") != "External"}


def png(w, h, depth, kind, rows, palette=b""):
    part = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return (b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, depth, kind, 0, 0, 0))
            + (part(b"PLTE", palette) if palette else b"") + part(b"IDAT", zlib.compress(b"".join(b"\0" + r for r in rows), 6)) + part(b"IEND", b""))


def dib(info, bits=None):
    """A Windows bitmap without a file header -> (extension, bytes), or None."""
    size, w, h, _, bpp, packed = struct.unpack_from("<IiiHHI", info)
    used = struct.unpack_from("<I", info, 32)[0] if size >= 36 else 0
    colours = (used or 1 << bpp) if bpp <= 8 else 0
    if bits is None:
        bits = info[size + colours * 4 + (12 if packed == 3 and size == 40 else 0):]
    if packed in (4, 5):
        return (".jpg" if packed == 4 else ".png"), bits
    if packed not in (0, 3) or bpp not in (1, 4, 8, 24, 32) or w < 60 or abs(h) < 40:
        return None
    step = (w * bpp + 31) // 32 * 4
    rows = [bits[y * step:y * step + step] for y in range(abs(h))]
    if len(rows[-1]) < (w * bpp + 7) // 8:
        return None
    if h > 0:
        rows.reverse()
    if bpp <= 8:
        pal = b"".join(info[k + 2:k + 3] + info[k + 1:k + 2] + info[k:k + 1] for k in range(size, size + colours * 4, 4))
        return ".png", png(w, abs(h), bpp, 3, [r[:(w * bpp + 7) // 8] for r in rows], pal)
    n, out = bpp // 8, []
    for r in rows:
        line = bytearray(w * 3)
        line[0::3], line[1::3], line[2::3] = r[2:w * n:n], r[1:w * n:n], r[0:w * n:n]
        out.append(bytes(line))
    return ".png", png(w, abs(h), 8, 2, out)


def drawing(data):
    """Old Windows drawings (.emf .wmf): return the bitmaps and the text inside them."""
    got, text, last = [], [], None

    def say(y, t):
        nonlocal last
        t = t.replace("\0", "")
        if t.strip():
            if text and y == last:
                text[-1] += t
            else:
                text.append(t)
            last = y

    def keep(pic):
        if pic:
            got.append(pic)

    i = 0
    if data[40:44] == b" EMF":
        while i + 8 <= len(data):
            kind, size = struct.unpack_from("<II", data, i)
            if size < 8 or i + size > len(data):
                break
            r = data[i:i + size]
            i += size
            try:
                if kind in (80, 81, 76, 77):
                    a, n, b, m = struct.unpack_from("<IIII", r, 48 if kind > 79 else 84)
                    if n and m:
                        keep(dib(r[a:a + n], r[b:b + m]))
                elif kind == 84:
                    y, n, at, opt = struct.unpack_from("<iIII", r, 40)
                    if not opt & 16:
                        say(y, r[at:at + n * 2].decode("utf-16-le", "replace"))
                elif kind == 70:
                    for a, b, e in ((b"\x89PNG\r\n\x1a\n", b"IEND", ".png"), (b"\xff\xd8\xff", b"\xff\xd9", ".jpg")):
                        k, z = r.find(a), r.rfind(b)
                        if 0 <= k < z:
                            keep((e, r[k:z + (8 if e == ".png" else 2)]))
            except (struct.error, IndexError):
                pass
    else:
        i = 40 if data[:4] == b"\xd7\xcd\xc6\x9a" else 18
        while i + 6 <= len(data):
            size, kind = struct.unpack_from("<IH", data, i)
            if size < 3 or i + size * 2 > len(data):
                break
            r = data[i:i + size * 2]
            i += size * 2
            try:
                skip = {0x0F43: 28, 0x0B41: 26, 0x0940: 22, 0x0D33: 24}.get(kind)
                if skip and len(r) > skip + 40:
                    keep(dib(r[skip:]))
                elif kind == 0x0A32:
                    y, _, n, opt = struct.unpack_from("<hhHH", r, 6)
                    at = 14 + (8 if opt & 6 else 0)
                    say(y, r[at:at + n].decode("cp1252", "replace"))
                elif kind == 0x0521:
                    n = struct.unpack_from("<H", r, 6)[0]
                    say(None, r[8:8 + n].decode("cp1252", "replace"))
            except (struct.error, IndexError):
                pass
    return got, "\n".join(text)


def chart(root):
    """The numbers behind a PowerPoint chart."""
    out = ["[Chart] " + " ".join(t.text or "" for x in root.iter(C + "title") for t in x.iter(A + "t"))]
    vals = lambda s, *tags: [v.text or "" for t in tags for x in s.findall(C + t) for v in x.iter(C + "v")]
    for s in root.iter(C + "ser"):
        names, nums = vals(s, "cat", "xVal"), vals(s, "val", "yVal")
        pairs = ["%s = %s" % (names[k] if k < len(names) else k + 1, v[:9]) for k, v in enumerate(nums[:40])]
        out.append("%s: %s" % (" ".join(vals(s, "tx")) or "values", "; ".join(pairs)))
    return "\n".join(out)


def pptx(path):
    """Return the text of each slide, its pictures, and the slides with something that could not be opened."""
    pages, media, lost = [], [], []
    with zipfile.ZipFile(path) as z:
        have, seen = set(z.namelist()), collections.Counter()
        rel = rels(z, "ppt/presentation.xml")
        order = [rel[s.get(R + "id")][1] for s in xml(z, "ppt/presentation.xml").iter("{http://schemas.openxmlformats.org/presentationml/2006/main}sldId") if s.get(R + "id") in rel]
        for n, name in enumerate(order, 1):
            t, pics = shape_text(xml(z, name)), []
            for kind, target in rels(z, name).values():
                if target not in have:
                    continue
                ext = os.path.splitext(target)[1].lower()
                if kind == "notesSlide":
                    note = "\n".join(l for l in shape_text(xml(z, target)).split("\n") if not l.isdigit())
                    if note.strip():
                        t += "\n[Speaker notes]\n" + note
                elif kind == "chart":
                    t += "\n" + chart(xml(z, target))
                elif kind == "diagramData":
                    t += "\n[Diagram] " + "; ".join(shape_text(xml(z, target)).split("\n"))
                elif kind == "chartEx":
                    lost.append(n)
                elif kind == "image" and ext in PICTURES:
                    pics.append((ext, z.read(target)))
                elif kind == "image" and ext in (".emf", ".wmf"):
                    data = z.read(target)
                    got, words = drawing(data)
                    pics += got
                    if words:
                        t += "\n[Text in a drawing] " + words
                    if not got and len(words) < 20 and len(data) > 3000:
                        lost.append(n)
                elif kind == "image" and ext != ".svg":  # an svg always has a png twin
                    lost.append(n)
            keys = [hashlib.md5(d).hexdigest() for _, d in pics]
            seen.update(set(keys))
            pages.append(t)
            media.append(list(zip(keys, pics)))
    often = {k for k, c in seen.items() if c > max(3, len(pages) * .2)}  # logos and backgrounds
    return pages, [[p for k, p in m if k not in often] for m in media], sorted(set(lost))


def docx(path):
    with zipfile.ZipFile(path) as z:
        body = xml(z, "word/document.xml")
    out = []
    for e in body.iter():
        if e.tag == W + "p":
            t = "".join((x.text or "") if x.tag == W + "t" or x.tag in TEXT else "\t" if x.tag == W + "tab" else "" for x in e.iter())
            if t.strip():
                out.append(t.strip())
    return chunks(out)


def chunks(lines, size=2200):
    """Files without pages are cut into numbered pieces so they can still be pointed at."""
    pages, cur, n = [], [], 0
    for l in lines:
        if n > size:
            pages.append("\n".join(cur))
            cur, n = [], 0
        cur.append(l)
        n += len(l)
    return pages + (["\n".join(cur)] if cur else [])


def modern(path):
    """Old office files -> new ones, with LibreOffice if it is there. Returns the new path or None."""
    office = shutil.which("soffice") or shutil.which("libreoffice") or next((p for p in ["/Applications/LibreOffice.app/Contents/MacOS/soffice"] if os.path.exists(p)), None)
    ext = os.path.splitext(path)[1].lower()
    if not office or ext not in OLD:
        return None
    d = tempfile.mkdtemp(prefix="lectures-")
    run([office, "-env:UserInstallation=file://" + d.replace(os.sep, "/") + "/profile", "--headless", "--convert-to", OLD[ext], "--outdir", d, path])
    new = os.path.join(d, os.path.splitext(os.path.basename(path))[0] + "." + OLD[ext])
    return new if os.path.exists(new) else None


def pictured(path):
    """PDF pages that hold a picture of a useful size which is not a logo."""
    at, count = [], collections.Counter()
    for l in run(["pdfimages", "-list", path]).decode("utf-8", "replace").split("\n")[2:] if shutil.which("pdfimages") else []:
        c = l.split()
        if len(c) > 10 and c[0].isdigit() and c[2] == "image" and int(c[3]) * int(c[4]) > 60000:
            at.append((int(c[0]), c[10]))
            count[c[10]] += 1
    return sorted({p for p, o in at if count[o] < 4})


def load(path):
    """Return a dict: pages (or None), media per page, note, lost pages, pages with pictures."""
    ext = os.path.splitext(path)[1].lower()
    full = lambda pages, media=None, note="", lost=(), pics=(): dict(pages=pages, media=media, note=note, lost=list(lost), pics=list(pics))
    piece = "no page numbers in this kind of file: numbers are pieces of about one page"
    try:
        if ext == ".pdf":
            p = pdf(path)
            return full(p, note="" if p is not None else "no PDF reader found: read this file with your own tools", pics=pictured(path))
        if ext in OLD:
            new = modern(path)
            return dict(load(new), note="old format, converted") if new else full(None, note="old format: open it and save it as PDF or PowerPoint")
        if ext in (".pptx", ".ppsx", ".pptm"):
            p, m, lost = pptx(path)
            return full(p, m, lost=lost, pics=[n for n, x in enumerate(m, 1) if any(len(d) > 6000 for _, d in x)])
        if ext == ".docx":
            return full(docx(path), note=piece + ". Pictures in it were not read")
        if ext in (".txt", ".md", ".html", ".htm"):
            with open(path, encoding="utf-8", errors="replace") as h:
                t = h.read()
            if ext.startswith(".htm"):
                t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", t)))
            return full(chunks([l.rstrip() for l in t.split("\n") if l.strip()]), note=piece)
        if ext in PICTURES:
            return full([""], note="a picture: look at it")
    except Exception as e:
        return full(None, note="could not be read (%s)" % (str(e) or type(e).__name__))
    return full(None, note="this file type is not supported: save it as PDF first")


def tidy(pages):
    """Clean the spaces, and take out lines that stand on most slides, such as footers and templates."""
    pages = [re.sub(r"[ \t]{3,}", "   ", re.sub(r"\n{3,}", "\n\n", t)).strip() for t in pages]
    count = collections.Counter(l for t in pages for l in {x.strip() for x in t.split("\n")} if l)
    often = {l for l, c in count.items() if len(pages) > 7 and c > .4 * len(pages)} - {"[Speaker notes]"}
    notes = collections.Counter(l for t in pages for l in {x.strip() for x in t.partition("[Speaker notes]")[2].split("\n")} if l)
    often |= {l for l, c in notes.items() if c > 4}  # template text that nobody deleted
    if often:
        pages = [re.sub(r"\n{3,}", "\n\n", "\n".join(l for l in t.split("\n") if l.strip() not in often)).strip() for t in pages]
        pages = [re.sub(r"\n?\[Speaker notes\]\s*$", "", t) for t in pages]
    return pages, sorted(often, key=len, reverse=True)


def picture(path, page, dest):
    """Save one PDF page as a PNG. Returns True if it worked."""
    if shutil.which("pdftoppm"):
        run(["pdftoppm", "-r", "90", "-png", "-singlefile", "-f", str(page), "-l", str(page), path, dest[:-4]])
    else:
        try:
            import fitz
            with fitz.open(path) as d:
                d[page - 1].get_pixmap(dpi=90).save(dest)
        except Exception:
            pass
    return os.path.exists(dest)


def ocr(file, lang):
    t = run(["tesseract", file, "-", "--psm", "11", "-c", "debug_file=/dev/null"] + (["-l", lang] if lang else [])).decode("utf-8", "replace")
    return "\n".join(l.strip() for l in t.split("\n") if len(re.findall(r"\w", l)) > 1)


def sheets(shots, dest):
    """Put nine small pages on one picture, each with its number, so many pages can be looked at quickly."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return 0
    try:
        font = ImageFont.load_default(26)
    except TypeError:
        font = ImageFont.load_default()
    w, h, made = 560, 430, 0
    for i in range(0, len(shots), 9):
        sheet = Image.new("RGB", (w * 3, h * 3), "white")
        draw = ImageDraw.Draw(sheet)
        for j, (name, file) in enumerate(shots[i:i + 9]):
            x, y = j % 3 * w, j // 3 * h
            try:
                with Image.open(file) as im:
                    im = im.convert("RGB")
                    im.thumbnail((w - 12, h - 40))
                    sheet.paste(im, (x + 6, y + 34))
            except Exception:
                pass
            draw.text((x + 8, y + 2), name, fill="#b3261e", font=font)
        made += 1
        sheet.save(os.path.join(dest, "sheet-%02d.jpg" % made), quality=82)
    return made


def spans(ns):
    out = []
    for n in ns:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == b else "%d-%d" % (a, b) for a, b in out)


def wanted(s):
    """L2:5,8-10 -> {("L2", 5), ...}"""
    got, lec = set(), None
    for x in filter(None, re.split(r"[,\s]+", s or "")):
        if ":" in x:
            lec, x = x.split(":", 1)
        a, _, b = x.partition("-")
        got.update((lec, n) for n in range(int(a), int(b or a) + 1))
    return got


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("material", nargs="+", help="a folder or files")
    ap.add_argument("--out", required=True, help="your work folder")
    ap.add_argument("--pages", help="pages to save as pictures, like L2:5,8-10")
    ap.add_argument("--no-ocr", action="store_true", help="do not read text inside pictures")
    ap.add_argument("--ocr-lang", default="", help="tesseract language, like eng+ita")
    a = ap.parse_args()
    files = []
    for m in a.material:
        if os.path.isdir(m):
            for d, dirs, names in os.walk(m):
                dirs[:] = sorted((x for x in dirs if not x.startswith((".", "_"))), key=natural)
                files += [os.path.join(d, n) for n in sorted(names, key=natural) if not n.startswith((".", "~$"))]
        else:
            files.append(m)
    if not files:
        sys.exit("No files found.")
    out = os.path.join(a.out, "_material")
    pics = os.path.join(out, "pictures")
    os.makedirs(pics, exist_ok=True)
    want, unread, decks = wanted(a.pages), [], []
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")  # several pages at once beats one page with several threads
    pool = ThreadPoolExecutor(max(2, min(6, (os.cpu_count() or 2) - 1)))
    for f, d in zip(files, pool.map(load, files)):
        if d["pages"] is None:
            unread.append((os.path.basename(f), d["note"]))
            continue
        d["pages"], d["often"] = tidy(d["pages"])
        d.update(id="L%d" % (len(decks) + 1), f=f)
        decks.append(d)
    # pages with almost no text are pictures: save them, read the text inside them. So are the pictures on slides.
    jobs = []
    for d in decks:
        d["few"] = [n for n, t in enumerate(d["pages"], 1) if len(re.findall(r"\w+", t)) < FEW]
        for n in sorted(set(d["few"]) | (set(d["pics"]) if d["media"] else set()) | {n for l, n in want if l == d["id"]}):
            if 1 <= n <= len(d["pages"]):
                jobs.append((d, n))

    def shoot(job):
        d, n = job
        base, got = os.path.join(pics, "%s-%03d" % (d["id"], n)), []
        ext = os.path.splitext(d["f"])[1].lower()
        if ext == ".pdf":
            if picture(d["f"], n, base + ".png"):
                got.append(base + ".png")
        elif ext in PICTURES:
            shutil.copyfile(d["f"], base + ext)
            got.append(base + ext)
        for j, (e, data) in enumerate((d["media"] or [[]] * n)[n - 1]):
            if e in PICTURES and len(data) > 6000:
                with open("%s-%d%s" % (base, j + 1, e), "wb") as h:
                    h.write(data)
                got.append("%s-%d%s" % (base, j + 1, e))
        text = "" if a.no_ocr or not shutil.which("tesseract") else "\n".join(filter(None, (ocr(g, a.ocr_lang) for g in got)))
        return got, text

    shots, read_by_ocr = [], 0
    for (d, n), (got, text) in zip(jobs, pool.map(shoot, jobs)):
        new = [("%s:%d" % (d["id"], n), g) for g in got]
        own = set(re.findall(r"\w+", d["pages"][n - 1].lower()))
        if text and len(set(re.findall(r"\w{2,}", text.lower())) - own) < 6 and own:
            d["few"].remove(n) if n in d["few"] else None  # a short text page, nothing hidden in a picture
        elif text:
            read_by_ocr += 1
            d["pages"][n - 1] += "\n[Text found in the picture, may hold mistakes]\n" + text
        if n in d["few"] or d["media"] or (d["id"], n) in want:
            shots += new
    left = sum(len(d["few"]) for d in decks)
    made = sheets(shots, pics)
    # text files, repeated slides, slides that say they matter
    inv, hints, seen = [], [], collections.defaultdict(list)
    for d in decks:
        with open(os.path.join(out, d["id"] + ".txt"), "w", encoding="utf-8") as h:
            h.write("# %s\n" % os.path.basename(d["f"]))
            if d["often"]:
                h.write("Left out, because it stands on most pages: %s\n" % " / ".join(d["often"])[:400])
            for n, t in enumerate(d["pages"], 1):
                at = "%s:%d" % (d["id"], n)
                h.write("\n=== %s ===\n%s\n" % (at, t))
                own = t.split("[Text found in the picture")[0]
                key = " ".join(re.findall(r"[^\W\d_]+", own.lower()))[:400]
                if OUTLINE.search(own):
                    continue
                if len(key.split()) >= 7:
                    seen[key].append(at)
                hit = HINTS.search(t)
                if hit:
                    hints.append("- %s has \u201c%s\u201d: %s" % (at, hit.group(0).strip(), re.sub(r"\s+", " ", t)[:170]))
        inv.append("| %s | %s | %d | %d | %s |" % (d["id"], os.path.basename(d["f"]).replace("|", "/"), len(d["pages"]),
                   sum(len(re.findall(r"\w+", p)) for p in d["pages"]),
                   "; ".join(filter(None, [d["note"], "pages with little text: " + spans(d["few"]) if d["few"] else "",
                   "pictures on: " + spans(d["pics"]) if d["pics"] else "", "**could not open something on: %s**" % spans(d["lost"]) if d["lost"] else ""])) or "text is readable"))
    inv += ["| - | %s | - | - | **%s** |" % u for u in unread]
    lost = sum(len(d["lost"]) for d in decks)
    with open(os.path.join(out, "inventory.md"), "w", encoding="utf-8") as h:
        h.write("# Inventory\n\n%d files read, %d pages. %d files could not be read. %s\n\n| Id | File | Pages | Words | Note |\n|---|---|---|---|---|\n%s\n"
                % (len(decks), sum(len(d["pages"]) for d in decks), len(unread),
                   "%d slides hold something that could not be opened." % lost if lost else "", "\n".join(inv)))
        if lost:
            h.write("\n**Not everything was read.** The slides marked \"could not open\" hold a drawing or chart in a format this script does not know. Look at them in another way, for example with a PDF of the same file. If you cannot, name these slides to the student.\n")
        if left or shots:
            h.write("\n%d pages have fewer than %d words of text. Look at their pictures before you write. %s\n" % (left, FEW,
                    "Text recognition read %d pictures. It makes mistakes, above all with numbers." % read_by_ocr if read_by_ocr else
                    "No text was read from pictures%s." % ("" if shutil.which("tesseract") else ", because tesseract is not installed")))
            h.write("%d pictures are in pictures/, named after their page, like L2-005.png. %s To save any other PDF page, run this again with --pages L2:5,8-10\n" % (len(shots),
                    "Look at every pictures/sheet-*.jpg first: nine pictures on each." if made else "There are no overview sheets, because the Python package Pillow is not installed."))
    rep = sorted(((v, key) for key, v in seen.items() if len(v) > 1), key=lambda x: -len(x[0]))
    with open(os.path.join(out, "emphasis.md"), "w", encoding="utf-8") as h:
        h.write("# What the lecturer stresses\n\nHints, not proof. A content slide shown five times matters. An outline slide shown five times is only an outline.\n\n## Slides shown more than once\n\n")
        h.write("\n".join("- %d times (%s): %s" % (len(v), ", ".join(v[:8]), key[:150]) for v, key in rep[:60]) or "- none")
        h.write("\n\n## Slides that say they matter\n\n" + ("\n".join(hints[:150]) or "- none") + "\n")
    print(open(os.path.join(out, "inventory.md"), encoding="utf-8").read())
    print("Repeated slides: %d. Slides that say they matter: %d. Picture sheets: %d." % (len(rep), len(hints), made))
    print("Next: read %s/emphasis.md, then every L*.txt file in full." % out)


if __name__ == "__main__":
    main()
