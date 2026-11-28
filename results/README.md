# One word or two? Results data

Anonymised results of the Voynich Talk reader study on uncertain word spaces in the Voynich manuscript (Beinecke MS 408). The survey ran from 30 October to 8 November 2026 at [voynichtalk.github.io/spaces](https://voynichtalk.github.io/spaces/), and the page in `docs/` is the exact survey people took. The results are presented in the Voynich Talk video *Uncertain Spaces*.

## The study in short

- **Task.** Each snippet shows five lines of the manuscript. Red brackets mark one spot on the centre line, and participants clicked **One word** or **Two words** (keys 1 / 2). It was a forced choice with no "unsure" option.
- **Clips.** There are 63 clips (`docs/clips/c01.jpg` to `c63.jpg`). The main question is about **or·aiin**, with 47 clips: 17 that ZL transcribes with a space, 11 joined and 19 uncertain. Three smaller sets add variation: ol·chedy (6), s·aiin (6) and dy·qo (4).
- **Transcription.** The classes come from ZL 3b (Zandbergen–Landini), where `.` is a certain space and `,` an uncertain one. Only paragraph text was used.
- **Order.** Clips came in random order. The first two clips came back as snippets 9 and 12, to check consistency, so a full run has 65 snippets.
- **Breaks.** After every 12 snippets, participants could stop or carry on, and the answers so far were saved at each break.
- **Before the clips**, three questions were asked:
  - How well do you know the manuscript? (0–3)
  - Do you know EVA? (0–3)
  - Where does EVA *q* usually stand in a word?
- **No registration.** Bots were caught with a hidden field.

## Who is in the data

Every run sent to the form was screened before any results were looked at. Only the 1,697 usable runs are published here.

| Step | Runs left |
|---|---|
| All runs received | 1,809 |
| Removed: identical answers to another run, the same answer to every snippet, or more than half the answers faster than 0.8 s | 1,755 |
| Removed: restarts. A run is treated as a restart when it has the same screen and the same self-ratings as an earlier run and starts less than an hour after that run ended. Only the first run is kept. | **1,697** |

Of the 1,697 runs, 1,248 completed all 65 snippets. Everyone with at least 12 answers is kept. The extra rule "drop a run if both repeats were contradicted" was tested and changed nothing, so it isn't used.

**Familiarity** is the sum of the two self-ratings, from 0 to 6. It is split into three groups: low 0–2 (1,410 people), middle 3 (210) and high 4–6 (77).

## Privacy

The survey page said: *"Anonymous: we store your answers and your three answers about yourself, nothing else."* This data follows that statement:

- Session ids are replaced by random participant ids (`P0001`…), assigned in random order, so they carry no link to the form or to the time someone took part.
- Timestamps, screen size and device pixel ratio are removed.
- The survey had no free-text fields and collected no names or e-mail addresses.

What remains is the answers (with response time and position) and the three self-ratings.

## Files

### `data/responses.csv`: one row per answer (91,944 rows)

| Column | Meaning |
|---|---|
| `participant` | random participant id |
| `position` | snippet number within the run, 1–65 |
| `clip` | clip id, the image `docs/clips/<clip>.jpg` |
| `item` | item id: `case\|folio.line\|spot` (see `items.csv`) |
| `answer` | `one` or `two` |
| `repeat` | 1 = the second showing of a clip (positions 9 and 12) |
| `rt_ms` | milliseconds from showing the clip to the click |
| `view` | `full` = whole clip shown; `centre` = narrow screen (under 600 px wide), where the centre of the clip was shown at full height |

### `data/participants.csv`: one row per usable run (1,697 rows)

| Column | Meaning |
|---|---|
| `know_manuscript` | 0 never heard of it · 1 seen a video or article · 2 follows the research, knows sections and scribes · 3 does own research |
| `know_eva` | 0 no · 1 seen it, can't read with it · 2 can read the script in EVA · 3 works with EVA transliterations |
| `familiarity` | `know_manuscript + know_eva`, 0–6 |
| `familiarity_group` | `low` 0–2, `middle` 3, `high` 4–6 |
| `q_position_answer` | answer to "where does EVA q usually stand?": `start` (correct), `middle`, `end`, `unsure` |
| `n_answers`, `completed` | number of answers; 1 = all 65 |
| `stopped_early` | 1 = clicked "Stop here" at a break |
| `survey_version` | 1.1 or 1.2 (1.2 only added the closing date; the task is identical) |

### `data/items.csv`: one row per clip (63 rows)

| Column | Meaning |
|---|---|
| `clip`, `item`, `case` | ids; case = `or-aiin`, `ol-chedy`, `s-aiin`, `dy-qo` |
| `folio`, `line` | locus as in ZL 3b |
| `spot` | `wN` = the space after word N of the line (counting from 0). `wN:k` = inside word N, after its k-th glyph (a joined case). |
| `zl_class` | ZL 3b: `space` (`.`), `uncertain` (`,`) or `joined` |
| `takahashi` | the same spot in Takahashi's 1999 transliteration (IT 2a, from voynich.nu): `space` or `joined`, or blank where the line could not be matched (only or·aiin clips were matched). For f31v.5, Takahashi reads *ar.aiin*. |
| `gap_px` | or·aiin only: the plain gap from the last ink of the r to the first ink of the a, in scan pixels, marked by hand by Koen Gheuens. Measured on the Beinecke JPEG scans the clips were cut from (a working set combining the 2014 and 2015 Yale captures). |
| `n_answers`, `n_two`, `share_two` | first showings only, all usable runs |
| `image`, `image_w`, `image_h` | clip image path and size |
| `bracket_*`, `space_*` | in clip pixels: the stretch framed by the red brackets, and the marked space |

### `analysis/reproduce.py`

This script recomputes the headline numbers from the three CSV files. It needs numpy, and scipy is optional. Run it from this folder with `python3 analysis/reproduce.py`. Its output is saved in `analysis/reproduce_output.txt`.

- The plain gap explains about 73% of the clip-to-clip variation in the share answering "two". This is held out, leave-one-clip-out. The crowd flips at about 11 px.
- For individual answers (people who finished, or·aiin):
  - one shared cut-off at about 11 px predicts 76%;
  - a personal cut-off per person, fitted without the clip it predicts, predicts 83%;
  - people repeated their own answer 87% of the time.
- Takahashi agrees with the crowd majority on 43 of 47 or·aiin clips, and on 17 of the 19 clips that ZL marks uncertain.
- On the 38 clips where ZL is certain, the majority of five random people agrees with ZL 91% of the time.
- Familiarity effects: or·aiin and dy·qo.

## Licence and citation

The data and documentation in this folder are released under [CC BY 4.0](LICENSE). The clip images are details of Beinecke MS 408 (Beinecke Rare Book & Manuscript Library, Yale University).

Please cite as: Koen Gheuens, *One word or two? Reader study on uncertain spaces in the Voynich manuscript*, Voynich Talk, 2026, https://github.com/voynichtalk/spaces.
