# Battle adapter: from a screenplay scene to an engine run

`engine/battle_adapter.py` turns one screenplay battle scene into one engine battle script and renders it.

- **Inputs:**
  - the literary scene from `screenplay/battles/Txx.json`;
  - the director plan from `screenplay/director/battles/Txx.json`;
  - the base demo battle `battles/Txx_*.json`.
- **Output:** video only, with the exact length of the scene or of a sub-range of it.

The engine scripts in `battles/` run 30–120 s, while the screenplay gives each battle its full Matrix length (T21 = 22 minutes; 881 minutes over T01–T81). The adapter fills that gap without editing `battles/`, `data/`, Excel or `screenplay/`.

## Interface (called by the film assembler)

```python
from engine.battle_adapter import build_engine_script, render_battle_scene, scene_pair

plan, lit = scene_pair("T21", "T21-S09")          # director scene + literary scene
script = build_engine_script("T21", plan, lit)    # engine-format battle JSON (dict), already validated
res = render_battle_scene("T21", plan, lit, "out/x/T21-S09.mp4",
                          res=(1280, 720), fps=24, start_ms=None, end_ms=None,
                          stills=None, cinematic_v3=True)
# res = {duration_s, frames, warnings, event_log_path, script_path, stills, ms_per_frame, out}
```

### `start_ms` / `end_ms`

- Both are **measured from the start of the scene**: 0 is the first frame of the scene, not the start of the battle timeline.
- Frames are `round(start·fps) … round(end·fps)`, so cutting a scene into pieces and joining them gives back exactly the whole scene.
- The simulation is fast-forwarded without painting up to `start_ms`, so troops, tide and the camera are where they would be in a full run.

### `stills`

- Times are in seconds from the start of the scene.
- Each still is written as `<stem>_<t>.png`.
- If `out_mp4` is a directory (or `None`), only the stills are rendered.

### Output files for a `.mp4` target

- **`<stem>.mp4`:** H.264, yuv420p, `+faststart`, **no audio track**.
- **`<stem>_events.json`:** the engine event log, moved so that 0 is the start of the clip, plus a `"scene"` block (battle, scene, sub-range, label).
  - `python -m engine.audio mix` reads it for the battle sound effects; it looks for `<video>_events.json` next to `<video>.mp4`.
  - Events from up to 3 s before the clip are kept and pinned to t = 0, so that orders already running still drive the ambient sound.
- **`<stem>_script.json`:** the exact engine script that was rendered, for reproduction.

### Command line

```bash
python -m engine.battle_adapter T21 T21-S03 --stills 10,30 --out out/battle_tests/       # stills only
python -m engine.battle_adapter T21 T21-S09 --start-ms 20000 --end-ms 32000 --out x.mp4  # sub-range video
python -m engine.battle_adapter T21 T21-S09 --out out/battle_tests/                      # whole scene → <dir>/T21-S09.mp4
python -m engine.battle_adapter T21 T21-S09 --script-only                                # print the engine JSON
python -m engine.battle_adapter --dry-run-all [--deep]                                   # build all 81 battles, no render
```

Other options:

- `--res 640x360` sets the resolution; width and height must be even.
- `--fps` sets the frame rate.
- `--no-v3` uses the V1 keyframe camera.

## How a scene is analysed

`analyse_scene()` reads the following inputs:

- the beats, shots, camera and `cut_in` of the director plan;
- the literary beats, light and audio;
- the voice cues (taken from the director plan, otherwise from the literary `lines`);
- the label;
- `historical_limits` and the `issues` text.

### Combat level

| Level | Meaning | What is shown |
|---|---|---|
| 0 | No army in the scene text | Landscape and life (fishing boats or villagers), place and year cards |
| 1 | An army or flags are mentioned | Flags of the sides named (`Kxx` in the visual text) and army groups at a distance |
| 2 | Symbolic action or action described as a representation (`tượng trưng`, `ước lệ`, `bóng`, `cờ`) | The two blocks of the base battle move towards each other; nobody fights for real (power 0) |
| 3 | An explicit combat clause in the visual beats, label `historical`, no "only symbolic" limit | The base battle is depicted, with no casualties (below) |

Caps by label:

- `tradition` (truyền thuyết) → at most level 2;
- `uncertain` → at most level 1.

Scenes with either label never show invented tactics as fact: no stakes, no fire, no arrows on maps.

### Words that are not combat

- The checks match whole words only.
- A word preceded by a negation (`không`, `chưa`, `tránh`, `chẳng`, `thay vì`, `bỏ qua`) does not count.
- Known false hits are blanked out: `đánh cá`, `nhạc rút`, `chiều sâu`, …
- Audio direction never raises the level; only the visual beats can.

### Scene mode

| Mode | When | Content |
|---|---|---|
| `staged` | Named characters (`NVxxx` with an asset), speakers, or generals, soldiers or villagers in the action text | Cast placed on a set by the water, extras, an optional dugout, eye-level camera |
| `combat` | Level 3 with no staged cast | The depicted base battle |
| `landscape` | Everything else | Landscape, flags, ambient life, cards, maps |

## Policy: what the adapter will not show

1. **No casualties anywhere.** The following are dropped or neutralised:
   - `kill` events;
   - `volley` with `hit` 0;
   - `cannon` with `hits` 0;
   - auto-fire with `accuracy` 0;
   - `fight` and `charge` with `power` 0.

   Arrows still fly and boats still run onto the stakes, tilt and stick, because the screenplay says so. Nobody falls.
2. **Fire** (`ignite`) only when the action text of a level-3 scene names fire (`lửa`, `cháy`, `đốt`, `hỏa công`).
3. **Stakes** only when:
   - the scene is level 3;
   - its action text mentions `cọc`;
   - the limits contain no `không dựng/vẽ/hiển thị … cọc`.

   Their layout comes from the base battle and is illustrative, so the scene carries the tag **"Minh họa ước lệ"**. The T21 limits forbid reconstructing the rows, numbers or tide times of the stakes.
4. **Label tags** are drawn top right in every frame:

   | Label | Tag |
   |---|---|
   | `dramatization` | "Tái hiện · hư cấu nghệ thuật" |
   | `tradition` | "Theo truyền thuyết" |
   | `uncertain` | "Minh họa · sử liệu chưa xác định" |
   | depicted combat | "Minh họa ước lệ" |
   | symbolic level 2 | "Minh họa tượng trưng" |

   **No tag on `historical` scenes, on purpose.** A `historical` staged scene (for example T21-S07, Ngô Quyền with his generals as the Toàn thư tells it) shows a recorded event. Its source is spoken in the narration and kept in the screenplay, so the frame carries no tag. The tag is kept for content the viewer must not take as record:
   - the three screenplay labels that require on-screen disclosure;
   - the adapter's own depictions: stake layouts and combat choreography ("Minh họa ước lệ"), and symbolic clashes ("Minh họa tượng trưng").

   Map inserts carry their own note instead (point 6).

5. **No narration is burned in.** `subs`, `captions` and `shouts` are always empty; narration goes to the separate SRT.
   - The only text drawn on screen is a short card (top left, DejaVu Serif) for graphic beats (`Chữ …`, `Tên …`). A card holds only the place and person names from the battle's pronunciation list and character assets, plus years, at most 4 items. Cards are hidden while a map is up.
   - Map titles and labels are the other on-screen text.
6. **Maps** come only from beats that *start* with `Bản đồ`, `Lược đồ`, `Sơ đồ` or `Trên bản đồ`. A map seen inside the world, such as "Ngô Quyền beside a map", is not an insert.
   - The map uses the base battle's `maps` land, rivers and mountains.
   - Arrows are kept only for the sides the beat names, and only when the beat asks for arrows or movement and the label allows it.
   - Stake marks are drawn only when the beat names `cọc`, labelled "Ký hiệu bãi cọc (ước lệ)".
   - Every map has a title: the cities and years the beat names, otherwise the base map's title (T21: "Trận Bạch Đằng năm 938").
   - Every map has the bottom note **"Sơ đồ ước lệ, không theo tỉ lệ"**, the same wording as `engine/assets/maps/MAP_P13.py`.
7. **Commander close-ups in combat** only when the beat names the commander or a general. The T21 S09 limits ask for wide framing and no close-ups of wounded people.

## Camera

The director shots are turned into V3 beats by `_Planner`.

- **Candidates:**
  - one beat per director shot;
  - for shots over 14 s with no dialogue, extra beats: one every 7.5 s in combat, one at the middle elsewhere;
  - a close on each line's speaker, 0.25 s before the line;
  - a reaction shot on long lines;
  - a two-shot after each line.
- **Spacing:** beats are at least 2.25 s apart; the higher-priority candidate wins. Two identical framings in a row are swapped for an alternate.
- **No repeats within 60 s:** the same shot kind on the same subject is not used twice within 60 s (`REPEAT_WINDOW`). The planner takes the next variant instead (another kind, another subject, a high angle on the set). Speaker close-ups timed to a dialogue line are exempt, so shot/reverse-shot still works.
- **Combat rotation:** wide shots alternate `army_wide` / `group_high`; medium and close shots cycle through:
  - `boat_close`;
  - `group_low` on foot troops;
  - `group_close`;
  - `group_medium` on own boats;
  - `flag`.
- **Landscape scenes** rotate through:
  - army;
  - flags;
  - ambient boats;
  - `vista_medium`;
  - `wide` / `high`;
  - `reveal` on dissolve shots.
- **Staged-scene shots:** `estab_set`, `high_set`, `two`, `close`, `react`, `detail_set`, `group_close`, `flag`.
- **Map inserts:** a beat mostly hidden under a map insert does not count as used, so the framing is still available after the map.
- **Detail shots** ("cận tay …") need an unarmed extra (villagers) as subject, framed as a medium close-up. With only armed extras the beat becomes a high angle on the set; a close on a spearman would put his shaft across the frame.
- **Staging of extras:**
  - generals stand on one side of the cast and soldiers on the other, each group facing outward (away from the cast);
  - within a row, extras are `REACH_GAP` apart: generals 3.4 m, spearmen 3.0 m;
  - villagers stand beyond the last spear point;
  - a single performer faces the generals' side;
  - in the two-shot, a single performer is framed with the nearest extra.

  The rigs hold spears and glaives level and forward. Measured on the idle sprites, a glaive reaches 2.6 m in front of the body and a spear 2.2 m. With these rules no blade points at, or crosses, anyone's head or neck, whatever the camera angle.

**Eye-level close shots:** the standard V3 dolly stays 20 m from the subject with zoom ≤ 7, so it cannot frame closer than a medium-full shot. Beats that carry `cu` are re-framed after `ActionTrack.update`. `cu` holds:

- `s`: pixels per metre, as a fraction of H;
- `eye`: where the eye line sits;
- `eye_h`: camera height;
- `push` / `side` / `drift`: camera moves.

The framing adapts to the subject:

- The eye height adapts to the measured sprite height, so riders, elephants and tall character assets keep their head in frame.
- **Headroom guard:** the scale is capped so the highest point of the subject's sprite (hat, helmet, rider's head) stays at least 7 % of H below the top edge (`HEADROOM`), with the eyes near the upper third. A shot that cannot hold the whole head at the requested size becomes a looser medium close-up; it never crops the face.
- People seen closer than 64 px/m are rastered at up to 512 px/m, instead of the V3 cap of 64, so faces stay sharp.
- Small boats seen close are rastered at up to 256 px/m.

## Look

- **Lighting:** LightingV3, strength 0.9 when the light text says `dịu`, `mềm` or `nhạt`, vignette 0.22.
- **Time of day:** taken from the light text.
- **Sky smoke:** added when the light text says `mây dày`, `u ám`, `khói` or `tối`.
- **River bank:** an earthen bank with wet edge, lapping lines, grass and pebbles is painted in front of the water. The estuary preset (BC22) otherwise leaves the near shore as a flat teal wash, and characters looked as if they stood in the river.
- **Night:**
  - one torch on the set;
  - landscape scenes get watch fires, and tents on dry presets;
  - a cool "moonlight" screen lift keeps the frame's average brightness at or above 0.18 on a phone. Maps are never lifted.

Engine modules were **not** edited. Every hook is a subclass inside the adapter: `AdapterTrack(ActionTrack)` and `AdapterDirector(Director)`. The raster cap for boats is raised by temporarily wrapping `lighting_v3.clamp`, only for the cap argument and only during that one draw call.

## Pilot QA fixes (renderer `battle-2`)

Lead QA ran `tools/film_build.py render PILOT_P13 --segments X3_P13-S05__T21-S07`. That segment is T21-S07, 0–60 s of the scene. The fixes:

- **Close shots:** the headroom guard; detail shots only on unarmed extras, otherwise a high angle on the set; no identical shot within 60 s.
- **Blades:** extras face outward with spacing based on weapon reach, so no blade points at or crosses the commander.
- **Map:** title, "Ký hiệu bãi cọc (ước lệ)" and "Sơ đồ ước lệ, không theo tỉ lệ".
- **Tag policy:** documented under point 4 of the policy.

`RENDERER_VERSION` is bumped to `battle-2` so segment checkpoints are re-rendered.

## Performance (measured)

- **One core**, 1280×720, V3 (`taskset -c 0`, `OMP_NUM_THREADS=1`, x264 veryfast on the same core):
  - T21-S02 0–8 s (staged dialogue): **≈ 202 ms per frame**, 192 frames.
  - T21-S09 20–32 s (depicted combat, after fast-forwarding 20 s): **≈ 195 ms per frame**, 288 frames, 56.6 s wall.
- **Stills only:** the first frames of a run cost 0.4–1.3 s each, because the sprite caches are filled at high raster.
- **Fast-forwarding** without painting is cheap: about 0.04 ms per frame on T21-S09, so a sub-range late in a scene costs only its own frames.
- **Whole series estimate:** 881 min × 60 × 24 fps ≈ 1.27 M frames × 0.2 s ≈ **70 core-hours**, or about 18 h on 4 cores with one scene per core.

## Checks

- **`python -m unittest tests.test_battle_adapter`** runs 16 tests in about 3 s:
  - every T21 scene builds and passes `director_v3.plan`;
  - the duration equals the scene;
  - beats start at 0 and increase;
  - long scenes use ≥ 3 framings with no hold over 20 s;
  - no narration on screen;
  - label tags;
  - no casualties;
  - label caps (uncertain → no stakes);
  - the word matcher and negation;
  - `_rebase_log`;
  - the dry run over all 81 battles;
  - a 160×90 sub-range render checked with ffprobe: h264, yuv420p, frame count, no audio track.
- **`--dry-run-all --deep`** builds every scene and steps the engine 3 frames.
- **Painting smoke test:** one still per mode per battle, 166 stills at 320×180, all OK.

## Dry run over T01–T81

Result: **81 battles, 559 scenes, 559 OK, 0 failed, 52,860 s = 881 min.**

| Breakdown | Counts |
|---|---|
| Combat level | 0: 305 · 1: 215 · 2: 32 · 3: 7 |
| Mode | staged 266 · landscape 289 · combat 4 |

The level-3 scenes are T05-S08, T21-S09, T31-S03 and T52-S05 in combat mode, and T46-S05, T53-S04 and T62-S04 in staged mode, with the army behind the cast.

Warnings (scenes still build, using a fallback):

- **Preset `palace` missing, `city` used:** T02-S01, T02-S02, T02-S04, T19-S01, T19-S02, T19-S03, T19-S06.
- **Preset `temple` missing, `village` used:** T32-S03.
- **The screenplay asks for a map but the base battle has no `maps`:** T04-S05, T05-S13, T10-S04, T41-S01, T44-S02. These beats get a landscape shot plus a card.
- **Missing character assets:** a speaker `NVxxx` without `engine/assets/characters/NVxxx.py` becomes a generic soldier. No such case in the current dry run.

## Known limits

- **No lip-sync or talking mouths.** Speakers are framed in a close-up while their line plays, but the sprites do not animate speech. Lines are only heard; they are never written on screen.
- **No action-specific animation** such as whittling stakes, rowing a dugout or carrying baskets. Detail beats show a tight close shot of the worker or soldier.
- **Combat comes from the base demo battle.** Its 30–120 s choreography is remapped to the scene's main action and stretched 0.8–2.5×. A long combat scene can show the same phase twice from different angles.
- **Maps reuse the base battle's geography.** Only 3 of the 559 scenes currently start with a map beat.
- **Some settings have no preset** (palace, temple, tomb); a fallback is used, and the place card and label carry the meaning. A setting that differs from the base battle drops water, stakes and props, and is capped at level 2.
- **Night landscapes with no people** stay quiet and dark even with watch fires. On the T55-S01 camp at night the honest score is about 6/10.
- **Same subjects in staged scenes:** dialogue extras come from a small set of rigs (general, spear, civilian). The rigs have no upright-spear pose (`engine/rig.py` draws spears level), so extras face outward instead. In a two-shot, the generals may therefore be seen from behind.
