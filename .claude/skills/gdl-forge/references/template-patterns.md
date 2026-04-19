# Template Patterns

## Units

GDL expects metres.
```
dia = {{ dn_haupt | si_meter }}           ! 100 → 0.1
len_m = {{ laenge_mm | si_meter }}
```

## Material

```
MATERIAL "{{ system_material }}"
PEN 1
```

## Conditionals

```
{% if sohle == 'zentrisch' %}
  ! zentrisch
{% else %}
  ! exzentrisch mit Scheitelgleichheit
{% endif %}
```

## Number formatting (always dot decimal)

```
BLOCK {{ 1.5 | gdl_number }}, {{ 2.5 | gdl_number }}, 1
```

## Norm reference as comment

```
! Norm: {{ norm_ref }}
```

## GDL 3D command cheat-sheet

| Shape | Command |
|---|---|
| Cube | `BLOCK x, y, z` |
| Cylinder | `CYLIND h, r` |
| Sphere | `SPHERE r` |
| Pipe bend (torus segment) | `ELBOW r_bend, alpha, r_cross` |
| Tube along path | `TUBE n_profile, n_path, mask, profile..., path...` |
| Revolved | `REVOLVE n, alpha, mask, x1, y1, x2, y2, ...` |

Full reference: `Archicad-Brain/wiki/concepts/GDL_3D_Bodies.md`.
