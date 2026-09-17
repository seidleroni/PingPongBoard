# 3D placement models

Every component reference has a 3D model assignment; H1-H4 are bare mounting
holes. The board uses embedded stock STEP models and project-local simplified
VRML models. `assignments.json` identifies the 17 references using local previews.

Open the PCB in KiCad 10 and choose View > 3D Viewer (Alt+3). Press D in the
viewer to show J4/J5, which are marked Do Not Populate. Close and reopen the PCB
from disk if the editor is displaying an earlier in-memory copy.

Local models represent placement and recognizable body shapes. They are not
supplier-certified mechanical models and omit terminal detail, molding,
connector keying and tolerances. They cannot establish cable or enclosure fit.
VRML previews do not supply exact STEP solids for a subsequent enclosure export.

| Preview | Nominal geometry used | Basis / limitation |
|---|---|---|
| TS1187A | 5.1 x 5.1 mm body; 1.5 mm actuator height; 2 mm actuator diameter | XKB drawing, height code A in selected TS-1187A-B-A-B; square cover simplifies actual outline |
| RGB1606 | 1.6 x 1.6 x 0.6 mm | EKINGLUX drawing; simplified lens and base |
| HRO USB-C | 8.94 x 7.3 x 3.26 mm | HRO drawing and footprint anchor; rectangular shell and simplified tongue |
| HR911105A | 16 x 21.4 x 13.5 mm | Jack drawing and footprint anchor; simplified shell, opening and indicators |
| FTSH105 | 3.43 x 6.35 mm body; ten pins | Samtec drawing; simplified housing, nominal 2.92 mm body and 3.05 mm exposed contacts; keying omitted |
| AP7361C | 3 x 3 mm body | Footprint body outline; illustrative 0.8 mm height |
| LAN8742A | 4 x 4 mm body | Footprint body outline; illustrative 0.9 mm height |
| TUSB320 | 1.6 x 1.6 mm body | Footprint body outline; illustrative 0.4 mm height |
| BQ24392 | 1.5 x 2 mm body | Footprint body outline; illustrative 0.6 mm height |
| ASE3225 | 3.2 x 2.5 mm body | Package outline; illustrative 1 mm height |

Drawing sources are in `docs/reference`; detailed land-pattern evidence is in
`docs/footprint-review.md`. The VRML files are original project-generated geometry,
not redistributed manufacturer CAD. Regenerate with
`uv run python scripts/build_preview_models.py` from the repository root.
The script only assigns preview models and writes their geometry; it preserves
footprint locations, pads, nets and other board content.

KiCad rendered both board faces to verify model loading and orientation. Placement
DRC retains zero schematic-parity issues, 304 unconnected items and the single
documented J1 silkscreen/library warning. The board is unrouted.
