<p align="center"><img src="media/demo.gif" alt="Slides turn into a study guide with a memory map, quiz cards and a practice test" width="860"></p>

# exam-fast-track

**Give your AI the lecture files. Get two study pages you can learn from tonight.**

A free skill for **Claude** and **ChatGPT**. It reads every slide, works out what is likely to be asked, and leaves out the rest.

- **Fast track**: quiz cards with the questions you are likely to get. Say the answer, then tap.
- **Study guide**: the whole course as one story, with a plan by the clock, a memory map, simple diagrams and a practice test.

Both pages are single files. They work on a phone, offline, with no account.

**Try it now, nothing to install:** [tap through the cards](https://a-imantha.github.io/exam-fast-track/examples/sleep/fast-track.html) · [open the study guide](https://a-imantha.github.io/exam-fast-track/examples/sleep/study-guide.html)

## Get started

Paste this into Claude Code or Codex:

```text
Set up https://github.com/a-Imantha/exam-fast-track for me. Read install.md first and follow it.
```

Then put your lectures in one folder and say:

```text
Make study pages from these lectures. I have 8 hours.
```

<details>
<summary><b>Install by hand</b>: Claude app, Claude Code, ChatGPT, Codex, other agents</summary>

| Where | How |
|---|---|
| **Claude app** | Plugins → Add → Add marketplace → Add from a repository → `a-Imantha/exam-fast-track`. Or upload `exam-fast-track-claude.zip` from the [latest release](https://github.com/a-Imantha/exam-fast-track/releases/latest) as a skill. Code execution must be on. |
| **Claude Code** | `/plugin marketplace add a-Imantha/exam-fast-track` and then `/plugin install exam-fast-track@exam-fast-track` |
| **ChatGPT website** | Download `exam-fast-track-chatgpt.zip` from the [latest release](https://github.com/a-Imantha/exam-fast-track/releases/latest). Plugins → Add ZIP file. Use it in **Work** mode. |
| **Codex** | `codex plugin marketplace add a-Imantha/exam-fast-track` and then `codex plugin add exam-fast-track@exam-fast-track` |
| **Other agents** | `npx skills add a-Imantha/exam-fast-track` |

It needs Python 3.8 or newer, no packages, no key. Scripts make no network calls.
</details>

## Why not just ask for a summary?

Because you get one. A summary of 700 slides is 700 slides in smaller print. The first version of this method gave 30,000 words for one exam. Nobody reads that the day before.

This skill does four things a plain prompt does not:

1. **It chooses.** It scores each topic by what the lecturer repeats, puts on summary slides, or can easily ask. That makes the cards. The rest gets one line or nothing.
2. **It gives facts a place.** The whole course sits on one picture, such as a body or a road, with one person walking through it. In the exam you walk the same way.
3. **It has a length limit.** At most 1,700 words per study hour, and a script counts them.
4. **It has to prove itself.** Every section names its slide, like L3 · 14. Numbers are checked again at the end. A number on a card that the guide does not have raises a flag.

## Diagrams that fit a phone

The AI does not draw. It picks one of 15 types and writes the words. So nothing overlaps, and every course looks the same.

<p align="center"><img src="media/diagrams.png" alt="Nine of the diagram types: flow, loop, curve, versus, stairs, balance, split, hub and scale" width="760"></p>

## See a finished example

[`examples/sleep`](examples/sleep) holds four small sample lectures about sleep and the two pages made from them. Open the [fast track](https://a-imantha.github.io/exam-fast-track/examples/sleep/fast-track.html) and the [study guide](https://a-imantha.github.io/exam-fast-track/examples/sleep/study-guide.html). The lectures were written for this repo.

## How it works

```text
lectures ──► extract.py ──► text with slide numbers ──► the AI reads, chooses, writes ──► course.md ──► build.py ──► 2 pages
             PDF, PowerPoint,                            one plain text file                            checks,
             Word, pictures                                                                             then builds
```

- **The AI writes one plain text file.** You can read it, correct it and keep it. [The format](skills/exam-fast-track/references/format.md) fits on a few screens.
- **A script checks it** and stops on mistakes: two right answers, a missing slide number, a card that is too long.
- **The page design is fixed**, in [one HTML file](skills/exam-fast-track/assets/page.html). That is why Claude and ChatGPT give pages that look the same.
- **No script allowed?** The same HTML file, opened by itself, is a [page maker](https://a-imantha.github.io/exam-fast-track/maker.html): paste the course file, save both pages. It runs in your browser and uploads nothing.

The reader opens PDF, PowerPoint, Word, text and pictures. It also gets the pictures, charts and old Windows drawings out of slides, and it says so if something could not be opened.

## What to expect

- In one test, Claude Sonnet turned 156 slides into 34 cards and a 3,000-word guide for a 4-hour plan. It took about 7 minutes.
- "Must know" is a **best guess** from your slides. It is not knowledge of your exam.
- AI makes mistakes. Tap "Show slide numbers" and check what matters to you.
- Wording differs between Claude and ChatGPT, because the models differ. The look and the method do not.
- Tested so far: Claude Code. The steps for ChatGPT, Codex and the Claude app follow their own help pages and have not been run yet. If a step is wrong, please [open an issue](https://github.com/a-Imantha/exam-fast-track/issues).
- ChatGPT's normal Chat cannot run the scripts inside a plugin. Use Work mode, or the page maker.

## Your files

Lectures stay where your AI app keeps them. The skill sends nothing anywhere. Most lecture slides belong to the teacher or the university, so share the pages with your study group, not with the internet.

## Help out

Good first things: a label file for your language, a new diagram type, a lecture file that the reader cannot open. See [CONTRIBUTING.md](CONTRIBUTING.md).

If it got you through an exam, a star helps the next student find it.

MIT License
