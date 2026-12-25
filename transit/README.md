# Transit

The graphics on my profile, and the code that draws them.

| Tool | Draws | Needs |
| :-- | :-- | :-- |
| `lightcurve.py` | `light*.svg`, daily, from public contributions | Python only |
| `plates.py` | the five project demonstrations | `Advertising.csv` from my Marketing Intelligence repository |
| `scenes.py` | `hero`, `saturn`, `finale` | the renders below |
| `render_sun.py` | Sun frames and corona, fully procedural | NumPy, SciPy, Pillow |
| `render_saturn.py`, `render_jupiter.py` | ray-traced planets | the same, plus textures |
| `render_blackhole.py` | light paths in a Schwarzschild spacetime | the same |
| `build_glyphs.py` | `glyphs.json`, outlined type | fontTools and Archivo |

Images on GitHub cannot run scripts or load fonts, so motion is CSS and SMIL, and all lettering is outlined. Every animation has a `-still` twin, served when the system asks for reduced motion.

**Credits.** Saturn and Jupiter textures: [Solar System Scope](https://www.solarsystemscope.com/textures/), CC BY 4.0, colour graded and re-projected. Typeface: [Archivo](https://github.com/Omnibus-Type/Archivo), SIL Open Font License 1.1. The PP-01 spacecraft is my own model.
