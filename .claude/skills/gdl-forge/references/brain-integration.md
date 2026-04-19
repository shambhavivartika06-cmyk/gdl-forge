# Brain Integration

gdl-forge uses two DEFT-Brains.

## Locating

Search upward from project root for `DEFT-Brain/Archicad-Brain` and `DEFT-Brain/Architecture-Brain`. On Dave's machine:
- `C:\Users\davet\OneDrive\Private Repos\DEFT-Brain\Archicad-Brain\`
- `C:\Users\davet\OneDrive\Private Repos\DEFT-Brain\Architecture-Brain\`

## Archicad-Brain — GDL mechanics

Read from `Archicad-Brain/wiki/concepts/`:

| Page | When |
|---|---|
| `GDL.md` | GDL overview |
| `GDL_3D_Bodies.md` | BLOCK, CYLIND, TUBE, REVOLVE, SHELL |
| `GDL_2D_Elements.md` | HOTSPOT2, RECT2, CIRCLE2 |
| `GDL_Non_Geo_Scripts.md` | Parameter, UI, Properties, Migration |
| `GDL_Attributes.md` | MATERIAL, PEN, FILL |
| `GDL_Library_Builder.md` | Pattern (parent concept) |
| `LP_XMLConverter.md` | Binary converter docs |

## Architecture-Brain — domain facts

Read from `Architecture-Brain/wiki/haustechnik/`:

| Page | When |
|---|---|
| `abwasser-rohrsysteme.md` | Overview HT/KG/SML |
| `ht-rohrsystem.md` | HT specifics |
| `kg-rohrsystem.md` | KG specifics |
| `sml-rohrsystem.md` | SML specifics |
| `abwasser-formstueck-katalog.md` | **Validation rules + angles** |

For new domains (structural steel etc.), adapt to the matching Architecture-Brain category (`konstruktion/`, `entwurf/`, ...).

## Citation rule

Every Brain-driven suggestion names the source path and section:
- "Per `Architecture-Brain/wiki/haustechnik/abwasser-formstueck-katalog.md` §Bögen, valid HT angles are 15°/30°/45°/67°/87°"
- "TUBE syntax per `Archicad-Brain/wiki/concepts/GDL_3D_Bodies.md:194`"
