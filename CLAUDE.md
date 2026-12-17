# CLAUDE.md: Windows handoff for the "Orbit" watch face

You are Claude Code, running on the user's **Windows** machine. The design work is finished
(done on Linux): `tools/generate_assets.py` produces every image layer, and `assets/layout.json`
holds all coordinates and hand pivots. **Your job is to get the user from this repo to a working
`Orbit.hwt` installed on their HUAWEI WATCH GT 6.** Theme Studio, the only tool that builds
`.hwt` files, runs on Windows, which is why this part happens here.

Read `README.md` and `docs/THEME_STUDIO.md` first. They contain the full layer table.

## Key facts

* Watch: HUAWEI WATCH GT 6 / GT 6 Pro. Round AMOLED, **466 × 466 px**, centre (233, 233).
* `.hwt` is a proprietary package. **Do not hand-craft one.** It must come from HUAWEI Theme
  Studio's export, or the watch may reject it.
* Hand pivots (inside each PNG, hand drawn pointing at 12): hour (11, 122), minute (9, 182),
  second (8, 218). The rotation centre on screen is always (233, 233).
* Installing needs an **Android** phone: HUAWEI Health from AppGallery, or Gadgetbridge.
  An iPhone can't sideload faces.

## Plan: work through these in order and confirm each with the user

### 1. Environment check
- `git pull` to make sure the repo is current.
- Check Python: `py -3 --version` or `python --version`. If it's present, run
  `py -3 -m pip install pillow` and then `py -3 tools/generate_assets.py`. Run `git status` to
  make sure regenerating didn't unexpectedly change the committed assets. Small pixel differences
  from different fonts are fine. If Python is missing, skip this: the committed `assets/` are
  complete.
- Look for Theme Studio. Check the Start menu entries and `C:\Program Files*` for "Theme Studio",
  plus `%LOCALAPPDATA%` and `%APPDATA%`. If it isn't installed, tell the user to download it from
  <https://developer.huawei.com/consumer/en/huawei-theme-studio/> ("Download now", which requires
  a free HUAWEI developer account sign-in) and install it. Wait for them.

### 2. Build the face in Theme Studio
Theme Studio is a GUI app, so pick the best route available:

**Route A: computer use available** (tools like `mcp__computer-use__*`). Drive Theme Studio
yourself, following `docs/THEME_STUDIO.md` step by step. Take screenshots to verify layer
placement in the simulator.

**Route B: edit the project files (try this before Route C).**
1. Ask the user to create an empty watch-face project in Theme Studio: New project →
   watch face → GT 6 / 466 × 466, named `Orbit`. Then save it, close it, and tell you the path.
2. Inspect the project folder (XML/JSON config + resource folders). Work out the schema
   from what Theme Studio wrote: background, pointer, and data-widget entries.
3. Copy the PNGs from `assets/` into its resource folders, and write the layer entries using the
   numbers in `assets/layout.json`. **Back up the folder first** (`<project>.bak`).
4. The user reopens the project. If Theme Studio complains or something is missing, restore the
   backup and fall back to Route C.

**Route C: guide the user.** Walk them through `docs/THEME_STUDIO.md` one table row at a time.
Give exact file paths (absolute Windows paths into this repo's `assets\`) and exact numbers, and
ask for a screenshot after the hands are placed.

Verify in the simulator: at 10:10 the hour hand should be just past 10 and the minute hand at 2.
The second hand should sweep around the centre cap. The date sits in the frame at 3 o'clock.
AOD mode should show outline hands on black.

### 3. Export
- Export/Build → `Orbit.hwt`. Ask the user to save it into this repo's `build\` folder
  (`build/` and `*.hwt` are git-ignored, so the package is never committed).
- If Theme Studio saves a project folder, it's worth committing as `theme-studio/Orbit/`,
  but only if it holds no account tokens or signing keys. Read the files and check before you
  add them.

### 4. Install on the watch
Explain both options from README §3 and let the user choose:
- **HUAWEI Health (Android, AppGallery version):** copy `Orbit.hwt` to the phone, then go to
  Devices → GT 6 → Watch faces, load the local package and tap Install. Use the same HUAWEI ID
  as Theme Studio, and register a test device in Theme Studio if it asks.
- **Gadgetbridge (Android, F-Droid):** pair the watch, then Install file → `Orbit.hwt`. This
  replaces the Health pairing. Known issue: installs reportedly fail on HarmonyOS 6.1 firmware
  (Gadgetbridge issue #6199).
- If installing fails with "insufficient memory", delete unused faces in Health first.

### 5. Wrap up
- Update `docs/THEME_STUDIO.md` with anything that differed in the real Theme Studio: menu
  names, the Theme Studio version, and the project-file schema if you used Route B.
- Commit with a clear message and push. Don't commit `.hwt` files, `build/`, or anything that
  looks like credentials or signing material.

## Ground rules
- Never invent Theme Studio menu names or file formats as fact. Look at what's on screen or on
  disk, and say when you're unsure.
- Ask before deleting or overwriting anything outside this repo.
