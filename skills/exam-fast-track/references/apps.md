# Delivering in each app

Find the app you are in, and do only that part.

## Claude app (web, desktop, phone) with code execution

1. Build in your working folder.
2. Give the student both files: `fast-track.html` and `study-guide.html`. They work offline in any browser.
3. If you can make artifacts or private pages, publish each file as it is, from the file. Do not retype or shorten it. The pages link to each other, so publish both, then build again with the two addresses and update them:

```
python3 SKILL/scripts/build.py WORK --fast-url "ADDRESS OF FAST TRACK" --guide-url "ADDRESS OF GUIDE"
```

New pages are private. Tell the student to share them from the page's own menu if someone else should read them.

## Claude Code

Put `WORK` in the student's project folder. Build, open both pages, check them. Publish as private pages if the session has an artifact tool, and give the two links. Otherwise give the file paths.

## ChatGPT in Work mode, and Codex

1. Scripts run there. Build as described in SKILL.md.
2. Attach both HTML files to your answer, and say: "Download them and open them in your browser." A preview inside the chat may not run the quiz.
3. If the tools for reading PDFs are missing, the script says so. Then read the files with what the app gives you, and write down slide numbers yourself.

## A chat that cannot run scripts

This is the case in ChatGPT's normal Chat, and in Claude with code execution turned off.

1. Read the lectures the student attached. Ask for them in parts if they are too many.
2. Write the course file following format.md. Send it in **one code block** that starts with the `---` line. Put a fence of four backticks around it, because the text may hold three. If it is too long for one answer, split it between parts and number the blocks.
3. Tell the student:
   - Open the page maker: https://a-imantha.github.io/exam-fast-track/maker.html. It runs in the browser and uploads nothing. Without internet, open `page.html` from the skill's `assets` folder instead. It is the same page.
   - Paste the block, or all blocks one after another. Press the button to make the pages.
   - Save both pages.
4. The page lists mistakes in the file. If the student sends them to you, correct only those lines.

Say openly that you could not check the pages yourself in this mode.

## Any app: long courses

More than about 600 slides is too much for one sitting in most apps. Finish the fast track for everything first. Then write the guide part by part, and save after each one. The files in `WORK` hold all progress, so a new chat can go on from there.
