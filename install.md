# Install exam-fast-track

This page is written for an AI that was asked to set up the skill. People can follow it too.

The skill is the folder `skills/exam-fast-track`. It needs Python 3.8 or newer and nothing else. It needs no account and no key, and it makes no network calls.

## First, find out where you are

| You are in | Do this |
|---|---|
| Claude Code | section 1 |
| Codex | section 2 |
| another coding agent that reads `SKILL.md` folders | section 3 |
| the Claude app or ChatGPT in a browser | section 4. You cannot install it for the user, but you can tell them the clicks |

## 1. Claude Code

The user types these two lines:

```
/plugin marketplace add a-Imantha/exam-fast-track
/plugin install exam-fast-track@exam-fast-track
```

You can run the same from a shell:

```bash
claude plugin marketplace add a-Imantha/exam-fast-track
claude plugin install exam-fast-track@exam-fast-track
```

It is ready in the next session.

## 2. Codex

```bash
codex plugin marketplace add a-Imantha/exam-fast-track
codex plugin add exam-fast-track@exam-fast-track
```

## 3. Any agent that reads skill folders

With Node installed:

```bash
npx skills add a-Imantha/exam-fast-track
```

Without Node, copy the folder. Ask the user before you replace a folder that is already there.

```bash
git clone --depth 1 https://github.com/a-Imantha/exam-fast-track ~/.exam-fast-track
mkdir -p ~/.claude/skills && cp -R ~/.exam-fast-track/skills/exam-fast-track ~/.claude/skills/
```

Codex and several other agents read `~/.agents/skills` instead of `~/.claude/skills`.

## 4. In the browser or the desktop app

**Claude**: Plugins → Add → Add marketplace → Add from a repository → `a-Imantha/exam-fast-track`. Or download `exam-fast-track-claude.zip` from the [latest release](https://github.com/a-Imantha/exam-fast-track/releases/latest) and upload it as a skill. Code execution must be on in the settings.

**ChatGPT** (website): download `exam-fast-track-chatgpt.zip` from the [latest release](https://github.com/a-Imantha/exam-fast-track/releases/latest), then Plugins → Add ZIP file. Use it in **Work** mode. The normal Chat can read the skill but cannot run its scripts.

Menus change. If a name is different, look for "Plugins" or "Skills" in the settings.

## Check that it works

Run this from the skill folder. It must end with two lines that start with `Wrote`.

```bash
mkdir -p /tmp/eft-check && { printf -- '---\ntitle: Test\nhours: 1\n---\n'; cat references/example.md; } > /tmp/eft-check/a.md
python3 scripts/build.py /tmp/eft-check
```

A few lines that start with `CHECK` are normal here, because the test holds one part only.

## Optional helpers

- `pdftotext` and `pdftoppm` (from poppler) read PDFs fast. Without them the script tries PyMuPDF and pypdf.
- `tesseract` reads the text inside pictures of slides.

Do not install these without asking the user.

## Then tell the user

> It is ready. Put your lecture files in one folder and say: **"Make study pages from these lectures. I have 8 hours."**
