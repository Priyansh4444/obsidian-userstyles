# UI audit

Good UI is invisible; misalignment is not. Screenshots can't prove two things line up, so each surface we style
has a spec that measures it in a real, logged-in browser and asserts the geometry.

- `specs/<name>.js`: one surface. A header names the style, page, optional iframe and viewport widths;
  `setup()` drives the page into the state to measure (runs with `page` and `wait`); `checks(P)` asserts the
  invariants with the probe.
- `probe.js`: the measuring library (`P`): `align` (shared column / centre line), `equals`, `grid` (4px),
  `gaps`, `centered`, `inside`, `textColumn`, `singleLine`, `legible`, `present`.
- `run.py`: opens a fresh tab per viewport through the `browse` CLI, injects this repo's CSS (Stylus copies are
  disabled on that tab), runs setup and checks, writes `results/<name>.json` (numbers only, no page text) and
  regenerates `STATUS.md`.

```sh
python3 audit/run.py                 # all specs
python3 audit/run.py youtube-search  # one spec
```

Rules:

1. Every fix to a surface adds or extends a check that fails on the old CSS and passes on the new.
2. After bumping a style's `@version`, re-run its specs and commit `results/` and `STATUS.md` with the change.
   CI (`tests/test_audit.py`) fails if a result is missing, failing, or older than the current version.
3. Surfaces with no spec are listed under "Not yet covered" in `STATUS.md`.
