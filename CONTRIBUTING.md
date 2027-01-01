# Contributing

Thank you. Small and concrete is best.

## Report a problem

Say which app you used, what you asked, and what came out. If a page looks wrong, a screenshot and the part of the course file are enough. **Please do not upload lecture files.** They usually belong to someone else. Describe the file type, or make a small one that shows the same problem.

## Change something

```bash
python3 -m unittest discover tests
python3 skills/exam-fast-track/scripts/build.py examples/sleep/course --out examples/sleep --linked
node tests/pages.mjs examples/sleep/fast-track.html examples/sleep/study-guide.html --maker skills/exam-fast-track/assets/page.html examples/sleep/course
```

The last line needs Node 22 and Chrome. It opens the pages at phone and laptop size, in light and dark, and uses them like a reader.

Rules that keep this useful:

- **No packages.** Scripts run on plain Python 3.8. The page is one file with no network calls.
- **A new diagram type** goes into `page.html` and `build.py`, with a line in `references/diagrams.md`, an example in `references/format.md` and one in `tests/fixtures/all-diagrams.md`. It must fit on a 360 pixel wide phone.
- **A new rule in SKILL.md** needs a reason: what went wrong without it?
- Write for people who read English as a second language.

## Where things are

| Path | What |
|---|---|
| `skills/exam-fast-track/SKILL.md` | what the AI does, step by step |
| `skills/exam-fast-track/references/` | the format, the diagrams, the writing rules, the apps |
| `skills/exam-fast-track/scripts/` | read lectures, check and build pages |
| `skills/exam-fast-track/assets/page.html` | the page itself, and the page maker |
| `.claude-plugin/`, `.codex-plugin/`, `.agents/`, `plugin.json` | settings for the app stores |
| `tools/` | makes the demo, the sample lectures and the ZIP files |
| `index.html`, `maker.html` | the small website with the live demo |

## Release

Raise the version in `SKILL.md` and the three `plugin.json` files (a test keeps them equal), add a line to `CHANGELOG.md`, merge. The release with both ZIP files is made automatically.
