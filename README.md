# How AI writes, in one sentence

Live at [avisharma.fyi/one-word](https://www.avisharma.fyi/one-word).

An interactive page that follows one sentence through a real language model: words become numbers, numbers gain meaning, words share context, a guess forms, and a word gets picked. Then it zooms back out to show the whole machine.

Everything on the page was recorded from [Qwen2.5-1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B), an open model. The page itself says what is simplified.

## Run it

Open `index.html` in a browser. It is one self-contained file; only the font loads from outside.

## Change it

Edit `template.html`, then rebuild:

    python3 build.py template.html data.json index.html

## Where the data came from

- `experiments_collect.py` runs the model and records tokens, attention, layer-by-layer guesses, odds and the number-deletion test
- `experiments_pack.py` and `experiments_map.py` turn that into `data.json`, including the word map

`data.json` in this repo has since had crude and sensitive words removed from the map, so a rerun will not match it exactly.

Made by Avi Sharma with Claude.
