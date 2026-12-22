# How AI writes, in one sentence

An interactive page that follows "The trophy didn't fit in the suitcase because it was too ___" through a real language model. It zooms from the sentence down to the model's raw numbers, then back out until the whole machine is in view. Live at https://www.avisharma.fyi/one-word.

## Who it's for

Product managers and tech people who use AI every day but haven't looked inside it. They get here from LinkedIn, mostly on phones, and will give it about three minutes. They already know that AI "predicts the next word", so a step earns its place only if it shows them something they haven't seen.

One question runs through the whole page: how does the model work out what "it" means? Every step should help answer it. If a new idea doesn't, it probably belongs on a different page.

## Rules

- **Every number is real.** It comes from a recorded run or a linked source. If something is simplified, "What's real here" at the bottom says so.
- **Don't fake cause and effect.** Example: picking "small" on the first screen doesn't change what "it" attends to, because the model reads left to right and can't see a later word. The page reports the real odds for "small" instead.
- **Credit other people's findings.** This page re-runs known ideas. It doesn't claim discoveries.
- **Plain, full sentences.** Explain the idea first, then name the term: "Each word looks back at the words before it... This step is called attention." No clipped slogans. If a phrase needs a second read, rewrite it.
- **Each step ends on what's still missing,** and the button asks that question. The next step answers it.
- **Things you can click look clickable.** Selected and unselected states should be obvious at a glance.

## Files

| File | What it is |
|---|---|
| `template.html` | The page. Edit this one. |
| `data.json` | Everything recorded from the model |
| `build.py` | Puts the data into the page and adds the link-preview tags |
| `index.html` | Built output. Never edit by hand. |
| `preview.html`, `preview.png` | Source and image for the link preview (1200 × 627) |
| `experiments_*.py` | How the data was recorded |

Rebuild after every edit:

    python3 build.py template.html data.json index.html

## How the page works

One canvas, one script, no libraries. Scroll position drives everything.

- `S`: the nine scenes. Each has a background colour, a `draw(b, u, m)` and a `hole()`, which is the spot the next scene zooms out of. `b` is the beat, `u` is progress through it (0 to 1) and `m` is the fade in from the previous beat.
- `BT`: the length of each beat in each scene. Every beat needs a matching `<div class="cap" data-b="scene.beat">` and one entry in `ASK`, the button labels, in the same order.
- The camera zooms in for the first four moves and out for the rest (`down`).
- `PLAN` is the five-step list, and `PIN` holds the buzzwords on the last screen.
- `HALF` and `MS` set where each stop rests and how long the trip there takes.
- On phones, `measure()` finds where the text ends and the picture starts below it.
- Bridge screens reset any example the visitor picked, so the words always match the picture.

In the browser console, `__z.to(__z.stopAt(n))` jumps to stop `n` (0 to 15).

### Values written by hand

These are tied to this sentence and this run. Check each one if the data changes: token IDs 37682 and 72600, "3.5 times" for Hindi, the 52% and 3% for "too", "size" coming before "big", the word positions used on the first screen and in attention, and any count in "What's real here".

## Recording new data

The model is Qwen2.5-1.5B, a download of about 3 GB. Needs `torch`, `transformers`, `scikit-learn`, `wordfreq` and `safetensors`. Work in a copy of this folder, because the scripts overwrite `data.json`:

    python3 experiments_collect.py    # runs the model; writes collect.json and map.npz
    python3 experiments_pack.py       # writes data.json
    python3 experiments_map.py        # rebuilds the word map and adds "it"

**Filter the word map before publishing.** It is built from a list of common English words that includes crude and sensitive ones. The words now in `data.json` have been filtered, so keep only those, and check any new ones by eye. This step is not scripted.

The deletion test is one random run. A rerun will break in slightly different ways, so update the captions to match.

## Before calling a change done

Look at all 16 stops at 1280 × 760, 390 × 780 and 375 × 640. The short one matters because LinkedIn's built-in browser cuts the height. Check that:

- text and picture never overlap, and nothing is cut off at the edges
- the zooms are smooth, including halfway through
- picking any example and moving on leaves no mismatch between words and picture
- the last button leads to "What's real here", and "Start again" works
- the console has no errors

## Publishing

The live copy is in the `avi-s9/avi-sharma-site` repo, which Vercel deploys from `main`. To update it:

1. Copy `index.html` and `preview.png` into `public/one-word/` in that repo.
2. Add this as the last line of the copied `index.html`, for visit counts: `<script defer src="/_vercel/insights/script.js"></script>`
3. Open a pull request and check its preview link on a phone.
4. Merge only after Avi says yes. Merging puts it live.

If the title changes, update it in `template.html`, `build.py`, `README.md`, `preview.html` (then re-export `preview.png`), and the homepage card in `src/components/Work.jsx` in the site repo.
