# Template Syntax

Conventions and patterns for authoring `.gdl.j2` Jinja2 templates that render to GDL source. The renderer provides custom filters for unit conversion and number formatting.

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

For complete GDL 3D command documentation, see the Archicad GDL Reference Guide or the `Archicad-Brain` wiki.
