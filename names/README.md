# Alternative halo nomenclatures (work in progress)

Marko Riikonen's naming alternatives for the Halo Sky Atlas: one workbook per table (`halo_names_*.xlsx`), built by the Python scripts in this folder. They are drafts. Groups, names and codes will be revised once every halo group is written, and the codes 300–846 are placeholders. Anyone is welcome to work on them. The concepts, the decisions so far and the work order are in the "Alternative nomenclatures" section of `../HANDOVER.md`.

## Running the scripts

The scripts use absolute paths under `/home/claude/names/`. In a fresh checkout, first link that path to this folder:

```
mkdir -p /home/claude && ln -s "$PWD" /home/claude/names
python3 build_tangent.py        # writes halo_names_tangent_wegener_arcs.xlsx
```

Each `build_*.py` writes its group's workbooks; `grep -l <workbook name> *.py` finds the script behind a workbook. They need Python 3 with openpyxl. Some read Marko's source tables in `in/`, and `build_tangent.py` reads `tangent_selfcross.json`.

## What else is here

- `in/`: Marko's source tables (his raypath lists, names and edits) that the scripts read.
- `tools/halotrace.py`: raypath tracer for a regular hexagonal cross-section.
- `tools/halotrace_any.py`: the same, by direction only (any convex cross-section with the hexagon's face directions), used for the Dec 2026 self-crossing check of the rotated, tangent and Wegener arcs.
- `*_facts.py`, `*_trace.py`, `*_check.py`, `helic_*.py`, `plate_helic.py` and the `.json` files: the ray tracing and checks behind the tables. `plots/` holds the odd radius Parry traces.
- `halo_names_odd_radius_plate_arcs_schemes.xlsx` is the current odd radius plate table. `halo_names_odd_radius_plate_arcs.xlsx` is an early version, kept for its history only. `build_parry_v1.py` is likewise superseded by `build_parry.py`.
