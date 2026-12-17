---
description: Draw a reviewable HVAC or plant-room flow schematic in editable SVG from equipment tags and connections.
name: hvac-mep-schematic-generator
---

# Chilled water loop

Ask for medium, boundaries, tagged equipment, port-to-port flow, design values with units and project symbol sheet. If inputs are sparse offer a labeled concept. Never invent capacities, valve positions or safety devices. Keep unknowns TBD. Do not issue construction or sizing advice.

1. Build an edge list with from-port, to-port, medium, direction and source. Trace each circuit back to its origin or a named external terminal. Flag disconnected ports, reversed arrows and ambiguous tees before drawing.
2. Copy loop.svg as editable geometry for a single chilled-water circuit. Replace topology before relabeling. Use conventional pump (circle with discharge triangle), isolation valve (opposed triangles), coil (zigzag), and equipment boundary (tagged box) symbols. Project legend takes precedence. Separate water and air paths. Mark connected tees with solid dots and leave crossings unjoined.
3. Use orthogonal paths, 40-unit grid, 32-unit minimum lettering, arrow on each run, solid teal CHWS supply and dashed rust CHWR return. Include a legend, sheet ID, revision, concept / NTS and unresolved points alongside the SVG. Escape XML text, use local geometry only.
4. Deliver source SVG, edge table and checklist. Parse XML, render at half size when possible, check clipping, labels, unique tags, count of edges against input and return continuity. Report unperformed checks.

Try CH-01 out → P-01 → V-01 → AHU-01 coil → CH-01 in. Expect four edges, one loop, flow and temperatures TBD.
