"""python3 -m unittest discover tests      Python 3.8+, no packages"""
import json, os, re, struct, subprocess, sys, tempfile, unittest, zipfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SKILL = os.path.join(ROOT, "skills", "exam-fast-track")
BUILD = os.path.join(SKILL, "scripts", "build.py")
EXTRACT = os.path.join(SKILL, "scripts", "extract.py")


def rd(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as h:
        return h.read()


sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import build  # noqa: E402
import extract  # noqa: E402

HEAD = "---\ntitle: T\nhours: 1\nscene: %s\n---\n"
PART = "# P\nplace: %s\nminutes: 50\nstory: s\nasks: a\n## S\ncue: c\ntext [[L1:1]]\n"


def problems(text):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "a.md")
        with open(f, "w", encoding="utf-8") as h:
            h.write(text)
        _, e, w = build.check(build.read(f))
    return e, w


class Checker(unittest.TestCase):
    def one(self, extra, say, scene="road", place="x"):
        e, _ = problems(HEAD % scene + PART % place + extra)
        self.assertTrue(any(say in x for x in e), "expected %r in %s" % (say, e))

    def test_good(self):
        self.assertEqual(problems(HEAD % "road" + PART % "x")[0], [])

    def test_bad_blocks(self):
        for extra, say in [
            ("::: flwo\na\n:::\n", "unknown block"), ("::: flow\na\nb\n:::\n", "caption"),
            ("::: def\nnever closed\n\n## Next\ncue: c\n", "never closed"), ("::: loop\na\nb\ncaption: c\n:::\n", "at least 3"),
            ("::: matrix\na\nb\ncaption: c\n:::\n", "exactly 4"), ("::: split\nhalf\ncaption: c\n:::\n", "value = Title"),
            ("::: card maybe\nq\na\n:::\n", "card must"), ("::: mcq\nq\n* a\n* b\n- c\nwhy: w\n:::\n", "exactly one right"),
            ("::: mcq\nq\n* a\n- b\n- c\n:::\n", "why:"), ("::: mcq 9\nq\n* a\n- b\n- c\nwhy: w\n:::\n", "points to part 9"),
            ("::: svg\n<svg viewBox='0 0 1 1' onload='x()'></svg>\ncaption: c\n:::\n", "may not hold scripts"),
            ("| a | b |\n|---|---|\n| 1 |\n", "1 cells"), ("## No cue\ntext\n", "needs a  cue"),
        ]:
            with self.subTest(extra=extra):
                self.one(extra, say)

    def test_places(self):
        self.one("", "is not on the body", "body", "garage")
        self.assertEqual(problems(HEAD % "body" + PART % "the heart")[0], [])

    def test_hints(self):
        card = "::: card must\nq\n- 77 things\n- b\n:::\n"
        self.assertTrue(any("77 is on the card but not" in x for x in problems(HEAD % "road" + PART % "x" + card)[1]))

    def test_errors_stop_the_build(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.md"), "w") as h:
                h.write(HEAD % "road" + PART % "x" + "::: nope\n:::\n")
            r = subprocess.run([sys.executable, BUILD, d], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertFalse(os.path.exists(os.path.join(d, "study-guide.html")))

    def test_text_cannot_break_out_of_the_page(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "a.md"), "w") as h:
                h.write(HEAD % "road" + PART % "x" + "</script><script>alert(1)</script> and a `<!--` opener\n")
            r = subprocess.run([sys.executable, BUILD, d], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            with open(os.path.join(d, "study-guide.html"), encoding="utf-8") as h:
                page = h.read()
            self.assertNotIn("</script><script>alert", page)


class Page(unittest.TestCase):
    page = rd("skills", "exam-fast-track", "assets", "page.html")

    def test_same_blocks_as_the_checker(self):
        wrap = re.search(r"const WRAP=\{(.*?)\};", self.page, re.S).group(1)
        self.assertEqual(sorted(re.findall(r"(?:^|,)(\w+):\(?\w*\)?=>", wrap)), sorted(build.DIAGRAMS))

    def test_works_offline(self):
        self.assertFalse(re.search(r"<(?:link|script|img)[^>]+(?:src|href)=[\"']?https?:|@import|url\(https?:|fetch\(|XMLHttpRequest", self.page))

    def test_no_comment_opener_in_script(self):
        self.assertNotIn("<!--", self.page[self.page.rindex("<script>"):])


class Website(unittest.TestCase):
    def test_links_lead_somewhere(self):
        site = "https://a-imantha.github.io/exam-fast-track/"
        for f in ("README.md", "index.html", "maker.html", "skills/exam-fast-track/references/apps.md"):
            text = rd(*f.split("/"))
            for u in re.findall(re.escape(site) + r"([\w/.-]*\w)", text) + re.findall(r'(?:href|src)="(?!https?:|#)([^"]+)"', text if f.endswith(".html") else ""):
                self.assertTrue(os.path.exists(os.path.join(ROOT, u)), "%s points to %s" % (f, u))

    def test_sample_pages_link_to_each_other(self):
        for f in ("fast-track.html", "study-guide.html"):
            self.assertIn('"linked": true', rd("examples", "sleep", f))


class Skill(unittest.TestCase):
    md = rd("skills", "exam-fast-track", "SKILL.md")

    def test_header(self):
        head = self.md.split("---")[1]
        name = re.search(r"^name: (.+)$", head, re.M).group(1)
        text = re.search(r"^description: (.+)$", head, re.M).group(1)
        self.assertEqual(name, "exam-fast-track")
        self.assertLessEqual(len(text), 1024)
        self.assertNotIn(": ", text)
        self.assertNotIn("<", text)
        self.assertLess(self.md.count("\n"), 500)

    def test_named_files_exist(self):
        for f in set(re.findall(r"SKILL/([\w/.-]+\.\w+)", self.md)):
            self.assertTrue(os.path.exists(os.path.join(SKILL, f)), f)

    def test_every_block_is_documented(self):
        doc = rd("skills", "exam-fast-track", "references", "format.md") + rd("skills", "exam-fast-track", "references", "diagrams.md")
        for b in build.DIAGRAMS + build.BOXES + build.OTHER:
            self.assertRegex(doc, r"(?:`|::: )%s\b" % b)

    def test_format_examples_are_valid(self):
        doc = rd("skills", "exam-fast-track", "references", "format.md")
        blocks = re.findall(r"^```\n(:::.*?)^```$", doc, re.S | re.M)
        self.assertGreater(len(blocks), 10)
        for b in blocks:
            e, _ = problems(HEAD % "road" + PART % "x" + b)
            self.assertEqual(e, [], b)

    def test_example_is_current(self):
        self.assertTrue(rd("skills", "exam-fast-track", "references", "example.md").endswith(rd("examples", "sleep", "course", "01-clock.md")))


class Plugin(unittest.TestCase):
    def test_versions_and_names_match(self):
        a, b, c = (json.loads(rd(*p)) for p in ((".claude-plugin", "plugin.json"), (".codex-plugin", "plugin.json"), ("plugin.json",)))
        v = re.search(r'version: "(.+)"', rd("skills", "exam-fast-track", "SKILL.md")).group(1)
        self.assertEqual({a["version"], b["version"], c["version"]}, {v})
        self.assertEqual({a["name"], b["name"], c["name"]}, {"exam-fast-track"})
        self.assertEqual(b["interface"], c["extensions"]["com.openai"]["interface"])

    def test_openai_limits(self):
        f = json.loads(rd(".codex-plugin", "plugin.json"))["interface"]
        self.assertLessEqual(len(f["displayName"]), 30)
        self.assertLessEqual(len(f["shortDescription"]), 30)
        self.assertLessEqual(len(f["defaultPrompt"]), 3)
        self.assertTrue(all(len(p) <= 128 for p in f["defaultPrompt"]))
        for k in ("composerIcon", "logo"):
            self.assertTrue(os.path.exists(os.path.join(ROOT, f[k])))


class Extract(unittest.TestCase):
    def test_slides_and_text(self):
        P, O = "http://schemas.openxmlformats.org/presentationml/2006/main", "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        slide = '<p:sld xmlns:p="%s" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:p><a:r><a:t>File %%d about enzymes</a:t></a:r></a:p></p:sld>' % P
        order = (10, 2, 1)  # the order on screen, which is not the order of the file names
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, "in"), os.path.join(d, "out")
            os.mkdir(src)
            with zipfile.ZipFile(os.path.join(src, "b.pptx"), "w") as z:
                z.writestr("ppt/presentation.xml", '<p:presentation xmlns:p="%s" xmlns:r="%s"><p:sldIdLst>%s</p:sldIdLst></p:presentation>'
                           % (P, O, "".join('<p:sldId id="%d" r:id="r%d"/>' % (k, k) for k in order)))
                z.writestr("ppt/_rels/presentation.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>'
                           % "".join('<Relationship Id="r%d" Type="%s/slide" Target="slides/slide%d.xml"/>' % (k, O, k) for k in order))
                for k in order:
                    z.writestr("ppt/slides/slide%d.xml" % k, slide % k)
            with open(os.path.join(src, "a.txt"), "w") as h:
                h.write("Important: water boils at 100 degrees.")
            r = subprocess.run([sys.executable, EXTRACT, src, "--out", out, "--no-ocr"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            with open(os.path.join(out, "_material", "L1.txt"), encoding="utf-8") as h:
                self.assertIn("100 degrees", h.read())
            with open(os.path.join(out, "_material", "L2.txt"), encoding="utf-8") as h:
                t = h.read()
            self.assertLess(t.index("File 10 "), t.index("File 2 "))
            self.assertLess(t.index("=== L2:3 ==="), t.index("File 1 "))

    def bitmap(self):
        w, h = 80, 50  # bottom row blue, the rest red. Windows stores the bottom row first, as blue green red
        info = struct.pack("<IiiHHIIiiII", 40, w, h, 1, 24, 0, 0, 0, 0, 0, 0)
        return info, b"\xff\0\0" * w + b"\0\0\xff" * w * (h - 1)

    def check_picture(self, got):
        import zlib
        self.assertEqual([e for e, _ in got], [".png"])
        data = got[0][1]
        self.assertEqual(struct.unpack(">II", data[16:24]), (80, 50))
        n = struct.unpack(">I", data[33:37])[0]
        raw = zlib.decompress(data[41:41 + n])
        self.assertEqual(raw[1:4], b"\xff\0\0")
        self.assertEqual(raw[49 * 241 + 1:49 * 241 + 4], b"\0\0\xff")

    def test_picture_inside_emf(self):
        info, bits = self.bitmap()
        rec = lambda kind, body: struct.pack("<II", kind, len(body) + 8 + (-len(body) % 4)) + body + b"\0" * (-len(body) % 4)
        head = rec(1, b"\0" * 32 + b" EMF" + b"\0" * 44)
        pic = rec(81, b"\0" * 40 + struct.pack("<IIIIII", 80, 40, 120, len(bits), 0, 0) + b"\0" * 8 + info + bits)
        word = "Liver".encode("utf-16-le")
        text = rec(84, b"\0" * 28 + struct.pack("<iiIII", 0, 7, 5, 76, 0) + b"\0" * 20 + word)
        got, words = extract.drawing(head + pic + text + rec(14, b"\0" * 12))
        self.check_picture(got)
        self.assertEqual(words, "Liver")

    def test_picture_inside_wmf(self):
        info, bits = self.bitmap()
        rec = lambda kind, body: struct.pack("<IH", (len(body) + 6) // 2, kind) + body
        self.check_picture(extract.drawing(b"\0" * 18 + rec(0x0F43, b"\0" * 22 + info + bits))[0])

    def test_broken_drawing_is_no_crash(self):
        for junk in (b"", b"x" * 500, b"\0" * 40 + b" EMF" + b"\xff" * 300):
            self.assertEqual(extract.drawing(junk)[0], [])

    def test_chart_numbers(self):
        c = "http://schemas.openxmlformats.org/drawingml/2006/chart"
        x = ('<c:chartSpace xmlns:c="%s"><c:ser><c:tx><c:v>Men</c:v></c:tx><c:cat><c:pt><c:v>2010</c:v></c:pt></c:cat>'
             '<c:val><c:pt><c:v>12.5</c:v></c:pt></c:val></c:ser></c:chartSpace>' % c)
        self.assertIn("Men: 2010 = 12.5", extract.chart(extract.ET.fromstring(x)))

    def test_template_notes_are_dropped(self):
        pages, gone = extract.tidy(["Slide %d says something new\n[Speaker notes]\nUse a large font" % k for k in range(9)])
        self.assertEqual(gone, ["Use a large font"])
        self.assertEqual(pages[3], "Slide 3 says something new")


if __name__ == "__main__":
    unittest.main()
