# MEMORY.md: project knowledge

Persistent facts for any agent picking up this repo. Update this file when a fact changes. Put dated entries in the log at the bottom.

## Event

- AWS Builder Center × WeMakeDevs, Bharat Builds Winter Hacks. Prompt: "Andaaz Se".
- Build window: 17 Dec 2026 08:00 IST to the end of Sun 20 Dec. Team submit target is **21:00 IST, 20 Dec**. The organiser cutoff is midnight IST.
- Submission needs a public repo with honest history, a YouTube video under 3:00 (checked signed out), a short write-up of problem, build and AWS use, and disclosure of AI tools.
- Judging: idea and impact, built on AWS, design and usability, execution, demo video. No published weights.
- AWS use is mandatory for prizes. AWS open-source projects (Strands Agents) count, including local execution.

## Team

- Mridul Jaiswal: owner, cooking expertise (nihari, makhni, korma, yakhni pulao), systems engineering.
- Sachi Jha: member (design, QA, video).
- Varun: member (speech and Strands agent). Takes the engineering role the handoff docs name "Shreyash".
- Task owners: see TEAM.md task board.

## Product in one line

Miraaz listens while someone cooks, keeps a changing model of the kitchen, and saves the family's method as a recipe a first-timer can follow, with the cook's own words at the steps that need them.

## Frozen demo (7 lines)

1. Consent, then Start.
2. "Aaj gajar ka halwa bana rahe hain." Dish is set.
3. "Do chamach ghee daala." Ghee is 2 chamach.
4. "Ab gajar daal ke bhuno." Carrots step is added, with no question.
5. "Jo ghee pehle daala tha, woh do nahi, dhai chamach tha." Ghee becomes 2½ with one revision. Carrots are untouched.
6. "Ab doodh daalo." Milk step with amount not specified. Cue question asked at a pause.
7. Cook's answer attaches as the cue for step 3. Stop, reopen, play the clip.

## What already exists

- `docs/miraaz/`: handoff, service plan, comparison, research PDF, explainer page (tracked).
- `docs/design.html`: design and workflow page. The same page is a private Claude artifact (link in `references/README.md`).
- The owner's local folder `Miraaz-Handoff/` (not tracked in git, beside this repo) holds:
  - `TEAM-FREEZE.html`: frozen scope. A summary is in `references/TEAM-FREEZE.md`.
  - `baseline/Miraaz-Model-Trials/`: working Python prototype (`engine.py`, `kitchen.py`, `voice.py`, `local_agent.py`, `smoke_strands.py`, `quantity_guard.py`, tests), with benchmark CSVs.
  - `speech/Miraaz-Live-ASR-Test/Miraaz-Live-ASR.html`: browser ASR test page.

## Measured results from the baseline (team's own runs, 19 Dec)

- 46 written utterances: rules alone got 36/46. Rules first with Qwen3.5 4B as fallback got 45/46. Corrections with rules got 9/9. No fine-tuning.
- Speech stress check: rules plus Qwen 4B got 48/48 on reference text and 36/48 on Whisper Small transcripts. **All four transcribed ghee corrections failed.** ASR is the weak link, not the LLM.
- Real Strands SDK with local Qwen 4B: 7.69 s to choose a question (including model load), then 6.13 s to extract a cue. CPU, text only.
- Known failures: "Do chamach ghee bilkul nahi daala tha" produced 2 spoons. "Agar chaar pyaaz lete toh swaad badal jaata" produced 4 onions.
- SraVaani 1.5 was not run (gated access).

## Machine facts (owner's laptop, 20 Dec 00:41 IST)

- Windows 11, Python 3.14.3 default, Python 3.13 also installed. Ollama not installed (task T05).
- `.venv` on Python 3.13 installs and imports cleanly: strands-agents 1.70.0 (with Ollama provider), faster-whisper 1.2.1, ctranslate2 4.9.4, fastapi 0.168.3, uvicorn 0.58.0, pydantic 2.14.4, numpy 2.5.5, onnxruntime 1.32.0, pytest 9.2.0, ruff 0.17.8, mypy 2.5.0.
- Claude in Chrome default device was not connected on 20 Dec.

## Log

- 2026-12-19: handoff, service plan, freeze and baseline trials written.
- 2026-12-20 00:41: design page made. Workspace brain files (this set) added from the "workspace brain first" method.
