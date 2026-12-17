# Assembling "Orbit" in HUAWEI Theme Studio

Theme Studio menus change between versions, so the labels below may not match yours exactly. All
numbers come from `assets/layout.json`. Coordinates are in pixels, with the origin at the top‑left
of the 466 × 466 screen and the screen centre at **(233, 233)**.

## 0. Prerequisites

* Windows PC
* HUAWEI developer account: <https://developer.huawei.com/consumer/en/>
* HUAWEI Theme Studio, downloaded from the developer site (search "Theme Studio")
* Huawei's official codelab: <https://developer.huawei.com/consumer/en/codelab/theme-Watchface/>

## 1. New project

1. **File → New → Watch face**.
2. Choose the device **HUAWEI WATCH GT 6 / GT 6 Pro**, or any round **466 × 466** HarmonyOS
   wearable profile if GT 6 isn't listed yet.
3. Name: `Orbit`. Author: your name.

## 2. Normal (active) mode layers, bottom to top

| # | Theme Studio element | File | Position / settings |
|---|---|---|---|
| 1 | Background → Image | `background.png` | x 0, y 0 |
| 2 | Date → Day (number, 2 digits, image font) | `digits/0.png … 9.png` | centre (341, 233), digit 16 × 24 |
| 3 | Health → Steps (number, image font) | `digits/0–9` | centre (171, 313), align centre |
| 4 | Health → Heart rate (number, image font) | `digits/0–9` | centre (295, 313), align centre |
| 5 | Pointer → Hour | `hand_hour.png` | rotation centre on screen (233, 233), pivot in image **(11, 122)** |
| 6 | Pointer → Minute | `hand_minute.png` | rotation centre (233, 233), pivot in image **(9, 182)** |
| 7 | Pointer → Second | `hand_second.png` | rotation centre (233, 233), pivot in image **(8, 218)** |
| 8 | Image (static) | `center_cap.png` | x 221, y 221 |

The "pivot in image" is the point inside the PNG that sits on the rotation axis. In some versions
it's called *anchor* or *rotation point*. Hands are drawn pointing at 12 o'clock.

## 3. Always‑on display (AOD)

Turn on **AOD / Standby** for the project and add:

| # | Element | File | Settings |
|---|---|---|---|
| 1 | Background | `aod_background.png` | x 0, y 0 |
| 2 | Pointer → Hour | `hand_hour_aod.png` | pivot (11, 122), centre (233, 233) |
| 3 | Pointer → Minute | `hand_minute_aod.png` | pivot (9, 182), centre (233, 233) |

The AOD artwork is mostly black, as Huawei's guidelines require for AOD faces, so it uses little
power.

## 4. Preview image

Set **Preview / Cover** to `assets/preview.png`. If Theme Studio asks for a smaller preview size,
export one with:

```bash
python3 -c "from PIL import Image; Image.open('assets/preview.png').resize((300,300), Image.LANCZOS).save('assets/preview_300.png')"
```

## 5. Test and export

1. Use the built‑in **simulator**: check the hands at 3:00, 6:00 and 10:10, and check the AOD.
2. **Export / Build** to produce `Orbit.hwt`.
3. Install it using one of the options in the main [README](../README.md#3-install-it-on-the-watch).
