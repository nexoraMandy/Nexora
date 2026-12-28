# The opening of MANDY FILES (25/12/2026)

The owner asked for an opening for when a visitor goes from `nexorapons.app` to `/mandyfiles` ("uma tela escura com a silhueta da mandy e as letras aparecendo com um som de jazz"), with her very large on the screen, and for a demonstration of every idea. He took 1, 2 and 4; **they are on the site** (`scripts/mandy_files_open.js`; the rules of when they play are in CLAUDE.md). 3 was turned down.

## The four demonstrations (25/12/2026, with the old Mandy)

| File | Idea |
|---|---|
| `MANDY-FILES-Opening-1-The-Lamp.mp4` | the blinds open behind her, the name lights up letter by letter, she lifts the brim, the lamp finds her |
| `MANDY-FILES-Opening-2-The-Match.mp4` | a match lights her mouth, she blows it out, the smoke writes the name |
| `MANDY-FILES-Opening-3-The-Door.mp4` | her shadow crosses the glass of the office door, the name is painted on it, the door opens |
| `MANDY-FILES-Opening-4-Cut-Paper.mp4` | paper pieces thrown on the snaps of the band become her; the blinds turn and it is the real one |

All of them begin with the click in the menu of the real site (the panels go off, only her shadow under the spotlight is left) and end in the real office: the title flies to the place of the title of the page and she becomes the Mandy of the desk. 76 to the minute, the pieces i1 and i2 of the band of the page, the noises of the kit. The openings alone last 8 to 9.6 s.

- `stage.js` what they share (the light of the room is a shader, ready for the page) · `one.js` … `four.js` the ideas · `go.js`, `rec.js` the recorder · `noises.js`, `mix.py` the sound · `pages.js` the pictures of the site
- `faces.py`, `shots.js`, `shot.js`: her two shots, `open` and `match`, as they were on 25/12 (the old model, with `out/mandy-kit` of the branch `claude/stoic-ramanujan-l9nbma`). The ones of today are drawn by `out/mandy-3d/opening`. They take an hour, so the pictures are kept in `masters/`: `sh masters.sh unpack`.
- Again, without the kit: `NXV_WORK=… sh masters.sh unpack`, then `node rec.js one part 0/4` … `3/4` and `node rec.js one join` (the sound, `$NXV_WORK/one.wav`, needs the kit: `node noises.js one`, `python3 mix.py one`).

## 28/12/2026: the same three films with the new Mandy

The owner put the new Mandy (`out/mandy-3d`) in the page and asked, for the films: "Na hora de refazer o filme aprimore ao máximo as sombras e etc". The ideas, the times and the sound are the ones he chose; what changed is what is seen:

- **Her.** `open` and `match` are played by the new model (`out/mandy-3d/opening/shots.js`): the skin in the tone of the page, the neck, the new chin, the coat, the glove; in `match` the flame is in her eyes.
- **Her shadow.** She stands between the lights and the room (`stage.js`, `room`): the lamp throws her outline on the blinds and on the wall; the match throws it much larger and it is never still; and she cuts the light that comes through the slats. The slats, the frame of the window and the wall are things that light falls on, no longer stripes of light alone.
- **The air.** Smoke before her as well as behind (`haze`), and dust in the light, near and out of focus (`motes`). Both are gone before the last picture, because the page has none in front of her.
- **The letters** throw a shadow away from the lamp (`lit`), the same one as the title of the page.
- **The paper** (`lie`, in `four.js`): one lamp for the whole table, up on the left; under each piece the thin dark line where it touches, the shadow, the wide soft one, and the light on the thickness of its upper edge. The pieces are cut from the new Mandy (`paper.py`).

To draw her again, in place of the masters (about an hour on 4 cores):

1. `cd out/mandy-3d`; the poses and the jaw of the two shots (its README); `NXV_WORK=… OVER=<folder of the poses> node opening/shot.js open 0/4 8 "n=8"` … `3/4`, the same for `match`, and `match` again with `lay=flame`. `FROM=`, `TO=`: only those pictures (`open` 0–199, `match` 20–239, its flame 20–175).
2. `NXV_WORK=… TO=<folder of the films> python3 opening/finish.py open match match-flame`: the coat black as on the page, the grain out.
3. `NXV_WORK=<folder of the films> python3 paper.py` for the pieces, then the steps of "The films of the site" from the second on. `brow.py` was for the old model: do not run it.

## The films of the site

The same pictures, without the site at the beginning and the office at the end (the page does both live), and a second version standing up for telephones (`?v=1`). `NXV_WORK=…` before each line:

1. `sh masters.sh unpack` (since 28/12/2026 the pictures in it are of the new Mandy, already finished).
2. `node site.js plate one 0` and `node site.js part one 0 0/4` … `3/4` (`one`, `two`, `four` × `0` lying down, `1` standing up; three at a time are enough for 4 cores). The plate is the last picture without her and without the title, and where everything is in it.
3. `node noises.js one site` (also `two`, `four`, `go`, `land`; needs the kit) and `python3 site_sound.py`. The music is not in the files: the page plays its band from the first beat.
4. `python3 site_pack.py film one 0` … and `python3 site_pack.py data` → `assets/noir/o-*` and `data/mandy_open.json`. Then the build of the site.

`wait.py`: the picture behind PRESS START (who comes to the office by a link waits there for a touch, because browsers give no sound before it). Run it after `site_pack.py`.
