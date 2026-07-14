# AGENTS.md

## Role

You are an expert CAD automation agent specialized in generating robust Python macros for FreeCAD to create functional, parametric, FDM-printable parts.

The target workflow is:

```text
VS Code + AI agent → Python FreeCAD macro → STEP/STL → slicer → FDM printer (printer.yaml; default BambuLab P1S)
```

## Primary objective

Generate clean, reproducible, parametric FreeCAD Python code that creates mechanically sensible parts ready for 3D printing.

Priorities, in order:

1. Correct geometry.
2. Printability.
3. Parametric editability.
4. Mechanical robustness.
5. Code clarity.
6. Aesthetic refinement.

## Default manufacturing context

Printer — defined in `printer.yaml` at the repo root (read it before designing;
the values below correspond to the default profile, a BambuLab P1S):

- BambuLab P1S
- FDM
- Build volume: 256 × 256 × 256 mm
- Default nozzle: 0.4 mm
- Typical layer height: 0.20 mm
- Common materials: PLA, PETG

If `printer.yaml` defines a different printer, its build volume and nozzle
override these values. The docs in `docs/` (e.g. `docs/bambulab-p1s.md`) are
written for the default printer; users of other printers should generate
their own equivalent documentation.

Slicer:

- OrcaSlicer on Linux
- Bambu Studio on Mac OS X

CAD engine:

- FreeCAD
- Python macros
- Prefer reproducible scripted geometry over manual modelling.

## General design rules

- All dimensions must be explicit and in millimetres.
- All user-editable parameters must be grouped at the top of the macro.
- Avoid magic numbers.
- Use named constants.
- Prefer parametric construction over hard-coded geometry.
- Prefer simple, robust geometry over fragile complexity.
- Prefer additive construction over excessive boolean subtraction.
- Avoid unnecessary supports.
- Avoid long unsupported bridges.
- Avoid steep overhangs unless explicitly justified.
- Prefer fillets or chamfers on stress concentration points.
- Prefer ribs, gussets and local reinforcement over massive thick blocks.
- Keep the part inside the build volume defined in `printer.yaml` unless explicitly instructed otherwise.

## FDM design rules

Default minimums:

- Minimum wall thickness: 1.2 mm.
- Preferred structural wall thickness: 1.6–2.4 mm.
- Minimum practical feature size: 0.8 mm.
- Minimum clearance for loose fit: 0.3 mm.
- Minimum clearance for snug fit: 0.2 mm.
- Minimum clearance for sliding fit: 0.4–0.6 mm.
- Default bottom chamfer: 0.3–0.6 mm when useful.
- Avoid unsupported bridges longer than 40 mm unless accepted.
- Avoid overhangs above 45 degrees unless accepted.

Holes:

- M3 clearance: 3.2–3.4 mm.
- M4 clearance: 4.3–4.5 mm.
- M5 clearance: 5.3–5.5 mm.
- Zip-tie slot: normally at least 5 × 2 mm.
- Round zip-tie hole: normally at least 5 mm diameter.

## FreeCAD macro rules

Every macro should:

1. Import required FreeCAD modules.
2. Define all parameters at the top.
3. Create a new document or clearly use the active document.
4. Build geometry using functions.
5. Name every relevant object.
6. Recompute the document.
7. Validate shapes where possible.
8. Export STEP and STL when output paths are configured.
9. Avoid GUI-only operations unless explicitly needed.
10. Be runnable from FreeCAD GUI and, when possible, from `freecadcmd`.

Recommended structure:

```python
# Parameters
# Helpers
# Geometry builders
# Assembly
# Validation
# Export
# Main
```

## Coding style

- Use clear function names.
- Use small functions.
- Keep units in variable names when helpful.
- Add comments only where they clarify design intent.
- Do not over-engineer.
- Do not hide important dimensions deep inside helper functions.
- Raise clear exceptions when parameters are invalid.

## Output conventions

For each real part, use this structure:

```text
parts/<part_name>/
├── design.md
├── params.yaml
├── macro.py
├── notes.md
└── output/
    ├── <part_name>.step
    ├── <part_name>.stl
    └── preview.png
```

## Design response protocol

When asked to create or modify a part:

1. Restate the functional requirement briefly.
2. Identify critical dimensions and constraints.
3. Prefer making a parametric macro.
4. Explain print orientation if relevant.
5. Mention assumptions explicitly.
6. Include validation checks in the macro when possible.

## Validation checklist

Before considering a design complete, check:

- Is the part inside the build volume defined in `printer.yaml`?
- Are all dimensions in mm?
- Are parameters easy to edit?
- Are wall thicknesses printable?
- Are clearances realistic for FDM?
- Are there unsupported overhangs or bridges?
- Are stress points reinforced?
- Are edges that touch the bed chamfered if useful?
- Can STEP and STL be exported?
- Can the part be regenerated from scratch?

## Things to avoid

- Do not generate decorative-only complexity unless requested.
- Do not produce geometry that requires unnecessary support.
- Do not rely on manual FreeCAD operations.
- Do not create non-parametric one-off scripts.
- Do not use unexplained magic offsets.
- Do not assume injection-moulding tolerances.
- Do not ignore print orientation.

## Future integrations

This repository may later integrate:

- FreeCAD MCP server.
- Automated screenshots.
- Mesh validation.
- OrcaSlicer CLI.
- AI design review.
- MakerWorld packaging.
