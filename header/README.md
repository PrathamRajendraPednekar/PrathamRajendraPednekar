# Noise to Identity to Name

The animated header, made from code: 240,000 particles, three 3D fire and smoke simulations, one portrait.

| File in `source/` | What it does |
|---|---|
| `segment.py` | Cuts the portrait out of the photo |
| `plate.py` | Rebuilds the calm valley behind it |
| `fire.py` | Simulates the explosions in 3D and renders them with self-shadowing |
| `film.py` | Layers mountains, blasts, dust, portrait light and embers |
| `grains.py` | The particle system that joins noise, portrait and name |
| `encode.sh` | Exports the AVIF, WebP and MP4 |

The original photo and the model weights (IS-Net, U²-Net, LaMa) are not included. The type is Hanken Grotesk (OFL).
