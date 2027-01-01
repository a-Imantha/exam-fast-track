#!/usr/bin/env python3
"""Make the sample lecture PDFs in examples/sleep/lectures from the text below. Needs Google Chrome."""
import html, os, subprocess, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "examples", "sleep", "lectures")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
TEXT = """
@ 1 Two forces
# Lecture 1. Two forces that make us sleep
The science of sleep, sample course
# Outline
- What sleep is
- Sleep pressure and the body clock
- Light, melatonin and temperature
# What is sleep?
- A state of little movement and little response, with its own brain waves
- It is reversible: a sleeper can be woken. A person in a coma cannot.
# The two-process model (Borbély, 1982)
- Process S, sleep pressure: rises with every hour awake, falls during sleep
- Process C, the clock: a rhythm of about 24 hours
- We fall asleep easily when pressure is high and the clock stops its wake signal
# Sleep pressure is chemistry: adenosine
- Brain cells use ATP. Adenosine is what is left over, and it builds up while we are awake
- It slows the wake centres and makes us sleepy. Sleep clears it
# Caffeine
- Blocks the adenosine receptor. It does not remove adenosine
- Half-life about 5 hours (from 2 to 10 in different people)
- 200 mg at 16:00 leaves 100 mg at 21:00 and 50 mg at 02:00
# The master clock: SCN
- Suprachiasmatic nucleus, in the hypothalamus, about 20,000 neurons
- In the dark it runs at about 24.2 hours, so it must be reset every day
# Light resets the clock
- Special cells in the retina hold melanopsin. They respond most to blue light, about 480 nm
- They signal straight to the SCN
- Evening light makes the clock later. Morning light makes it earlier
# Melatonin
- Made by the pineal gland when the SCN says it is dark
- Rises about 2 hours before the usual bedtime. Light stops it
- It says "it is night". It is not a strong sleeping pill
# Body temperature
- Core temperature is lowest about 2 hours before the usual wake time
- We fall asleep as it goes down and wake as it goes up
# Clocks differ
- Teenagers: the clock runs later, by up to 2 hours
- Jet lag: about 1 day per time zone. Flying east is harder, because the day must get shorter
# Take-home message
- Pressure and clock must agree
- Caffeine hides pressure. It does not pay it back
- Light is the strongest signal for the clock
@ 2 The night
# Lecture 2. What happens in a night
The science of sleep, sample course
# Outline
- How sleep is measured
- The stages
- The cycle through the night
# Polysomnography
- EEG: brain waves. EOG: eye movements. EMG: muscle tone
- Also breathing, heart rate and oxygen
# Stage N1 and N2
- Awake with eyes closed: alpha waves, 8-13 Hz
- N1: theta waves, 4-7 Hz. Light sleep, a few minutes
- N2: sleep spindles (11-16 Hz) and K-complexes
# Stage N3, deep sleep
- Slow waves, 0.5-2 Hz, in at least 20% of a 30-second page
- Hardest to wake from. Growth hormone peaks here
# REM sleep
- Found in 1953 by Aserinsky and Kleitman
- Fast, low waves like the awake brain. Rapid eye movements. Vivid dreams
- Muscles are switched off (atonia), except the eyes and the breathing muscle
# How much of each? Young adult
- N1 5%. N2 50%. N3 20%. REM 25%
# The cycle
- One cycle takes about 90 minutes. A night has 4 to 6 cycles
- Deep sleep fills the first third. REM fills the last third
- First REM about 90 minutes after falling asleep, 10 minutes long. Later ones last 30 minutes or more
# The cycle
- Cut the night short in the morning and you lose mostly REM
- Go to bed late and the clock still sets REM time
# Waking up: sleep inertia
- Waking from N3 leaves a person slow and confused, usually for 15 to 30 minutes
- A nap of 20 minutes ends before N3
# Age
- Newborn: about 50% REM
- Deep sleep falls steadily with age
# Take-home message
- Deep sleep early, REM late
- N2 is half the night
@ 3 What sleep gives
# Lecture 3. What sleep gives, and what its loss costs
The science of sleep, sample course
# Outline
- How much we need
- Memory, hormones, defence
- The cost of short sleep
# How much sleep? (National Sleep Foundation, 2015)
- Newborn 14-17 hours. School age (6-13) 9-11. Teenager (14-17) 8-10
- Adult (18-64) 7-9. Over 65: 7-8
# Memory
- Deep sleep (N3) replays facts from the hippocampus to the cortex
- N2 spindles and REM help skills. REM also works on emotional memory
- Sleeping before learning and sleeping after learning both help
# Hormones
- Growth hormone: biggest peak in the first deep sleep
- Cortisol: lowest around midnight, highest around waking
- Two nights of 4 hours: leptin -18%, ghrelin +28%, more hunger (Spiegel, 2004)
# Cleaning the brain
- In mice, the space between brain cells grows by about 60% in sleep, and waste is washed out (Xie, 2013)
- In humans this is still debated
# Defence
- People who slept under 6 hours caught a cold 4.2 times as often as people who slept over 7 (Prather, 2015)
# Sleep debt (Van Dongen, 2003)
- 6 hours a night for 14 days: as slow as after 1 night without sleep
- 4 hours a night for 14 days: as slow as after 2 nights without sleep
- The people did not notice how slow they had become
# Awake like drunk
- 17 to 19 hours awake: like a blood alcohol of 0.05%
- 24 hours awake: like 0.10%
# Heart and metabolism
- Blood pressure should fall 10-20% at night. No fall means a higher heart risk
- Short sleep goes together with high blood pressure, type 2 diabetes and obesity. This is a link, not proof of cause
# Take-home message
- Adults need 7 to 9 hours
- Sleep debt adds up, and we do not feel how much
@ 4 When sleep goes wrong
# Lecture 4. When sleep goes wrong
The science of sleep, sample course
# Outline
- Insomnia
- Sleep apnoea
- Narcolepsy, restless legs and night behaviour
# Insomnia: definition
- Trouble falling or staying asleep, with problems in the day, although there is enough time to sleep
- Chronic: at least 3 nights a week for at least 3 months. About 10% of adults
# Why it stays: the 3 P model (Spielman)
- Predisposing: a worrier, a light sleeper
- Precipitating: an exam, a loss, an illness
- Perpetuating: long hours in bed, naps, fear of not sleeping
# Treatment of insomnia
- First choice: CBT-I, a talking and training therapy
- Parts: less time in bed, bed only for sleep, calmer thoughts, relaxation
- Sleeping pills: second choice and short
# Obstructive sleep apnoea
- The throat closes again and again. Each stop lasts at least 10 seconds
- Loud snoring, gasps, sleepiness in the day
- AHI = stops and shallow breaths per hour. Normal under 5. Mild 5-14. Moderate 15-29. Severe 30 or more
# The apnoea loop
- Sleep, throat muscles relax, airway closes, oxygen falls, a short waking, airway opens, sleep again
# Apnoea: risk and treatment
- Risk: obesity, a thick neck, being a man, age, alcohol in the evening
- First choice: CPAP, a mask that holds the throat open with air pressure
- Also: weight loss, a mouth device, sleeping on the side
# Narcolepsy type 1
- The brain loses the cells that make orexin (hypocretin)
- Sleep attacks. Cataplexy: sudden weakness when laughing or surprised
- Test (MSLT): falls asleep within 8 minutes on average, and REM starts early in at least 2 naps
# Restless legs
- An urge to move the legs. Worse at rest and in the evening. Better with movement
- Check iron: ferritin in the blood
# Night behaviour
- Sleepwalking: from N3, first third of the night, no memory of it
- REM behaviour disorder: muscles are not switched off, the person acts out dreams, last third of the night. It can come years before Parkinson's disease
# Which test?
- Insomnia: a sleep diary for 2 weeks. Apnoea: a night recording. Narcolepsy: night recording plus MSLT
# Take-home message
- Insomnia: CBT-I first. Apnoea: CPAP first
- AHI 5, 15, 30
"""
CSS = """@page{size:254mm 143mm;margin:0}*{box-sizing:border-box}body{margin:0;font:22px/1.5 "Avenir Next",Helvetica,Arial,sans-serif;color:#18213a}
.s{width:254mm;height:143mm;padding:16mm 18mm;break-after:page;position:relative}.s:last-child{break-after:auto}h1{font-size:36px;margin:0 0 7mm;line-height:1.2}
li{margin:3mm 0}.n{position:absolute;right:9mm;bottom:7mm;font-size:13px;color:#667}.t{background:#1b2a52;color:#fff;display:grid;align-content:center}"""
def main():
    if not os.path.exists(CHROME):
        sys.exit("Set CHROME to your Chrome program")
    os.makedirs(OUT, exist_ok=True)
    for lec in TEXT.strip().split("\n@ ")[0:]:
        lec = lec.lstrip("@ ")
        name, body = lec.split("\n", 1)
        h = ""
        for n, s in enumerate(("\n" + body).split("\n# ")[1:], 1):
            t, *ls = [x for x in s.split("\n") if x.strip()]
            li = "".join("<li>%s</li>" % html.escape(x[2:]) for x in ls if x.startswith("- "))
            p = "".join("<p>%s</p>" % html.escape(x) for x in ls if not x.startswith("- "))
            h += '<div class="s%s"><div><h1>%s</h1>%s<ul>%s</ul></div><div class="n">%d</div></div>' % (" t" if n == 1 else "", html.escape(t), p, li, n)
        num, title = name.split(" ", 1)
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "l.html")
            open(f, "w", encoding="utf-8").write('<!DOCTYPE html><meta charset="utf-8"><title>%s</title><style>%s</style>%s' % (html.escape(title), CSS, h))
            out = os.path.join(OUT, "%s-%s.pdf" % (num, title.lower().replace(" ", "-")))
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--user-data-dir=" + os.path.join(d, "p"), "--no-pdf-header-footer", "--print-to-pdf=" + os.path.abspath(out), "file://" + f],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
            print("Wrote", os.path.relpath(out, ROOT))
if __name__ == "__main__":
    main()
