#!/usr/bin/env python3
"""Make the two ZIP files for a release in dist/.

  exam-fast-track-chatgpt.zip   the whole plugin, for ChatGPT: Plugins > Add ZIP file
  exam-fast-track-claude.zip    only the skill folder, for the Claude app
"""
import os, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKIP = {"__pycache__", ".DS_Store"}


def add(z, src, base):
    for d, names, files in os.walk(src):
        names[:] = sorted(n for n in names if n not in SKIP)
        for f in sorted(files):
            if f not in SKIP:
                p = os.path.join(d, f)
                info = zipfile.ZipInfo(os.path.relpath(p, base).replace(os.sep, "/"), (2027, 1, 1, 0, 0, 0))  # same files, same ZIP
                info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
                with open(p, "rb") as h:
                    z.writestr(info, h.read())


def main():
    out = os.path.join(ROOT, "dist")
    os.makedirs(out, exist_ok=True)
    with zipfile.ZipFile(os.path.join(out, "exam-fast-track-chatgpt.zip"), "w") as z:
        for name in ("plugin.json", "LICENSE", "README.md", ".codex-plugin", "skills", "media/icon.png"):
            p = os.path.join(ROOT, name)
            if os.path.isdir(p):
                add(z, p, ROOT)
            else:
                z.writestr(zipfile.ZipInfo(name, (2027, 1, 1, 0, 0, 0)), open(p, "rb").read(), zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(os.path.join(out, "exam-fast-track-claude.zip"), "w") as z:
        add(z, os.path.join(ROOT, "skills", "exam-fast-track"), os.path.join(ROOT, "skills"))
    for f in sorted(os.listdir(out)):
        with zipfile.ZipFile(os.path.join(out, f)) as z:
            print("%-34s %3d files  %4d KB" % (f, len(z.namelist()), os.path.getsize(os.path.join(out, f)) // 1024))


if __name__ == "__main__":
    main()
