# Mechanical CAD Starters (`build123d`)

Parametric Python CAD definitions for the shared **Photon Core** cartridge and all four form factors (community `v0.1` dimension goals, millimeters).

| Assembly | Envelope (`W x D x H mm`) | Core Slots (Goal) | Key Feature |
| --- | --- | --- | --- |
| `photon_core_blade` | `120 x 65 x 14` | 1 | Blind-mate optical ferrule bay (`CH-04`) |
| `personal_cube` | `160 x 160 x 160` | 2 | Silent passive anodized fin layout |
| `workstation` | `220 x 420 x 440` | 16 | Front-loading crystal blade bay |
| `stack_block` | `240 x 240 x 96` | 8 | 4 vertical alignment dowels + optical pass-throughs |
| `rack_2u_sled` | `482.6 x 600 x 88.9` | 32 | 19-inch 2U zero-water dry ambient sled |

```bash
python3 03_hardware/mechanical_cad/photon_chassis.py --dry-run
python3 03_hardware/mechanical_cad/photon_chassis.py --out build/
```
