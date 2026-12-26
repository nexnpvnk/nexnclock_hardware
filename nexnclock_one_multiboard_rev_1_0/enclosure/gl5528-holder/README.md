# GL5528 holder for R5 · Nexnclock One rev 1.0

Both versions have two round lead holes on the R5 pad centres and solid side sections running from the curved screen to the straight back edge. The open pocket faces the clear front panel. The screen shields the sensor from the NIXIE1 and NIXIE2 backlights.

| Version | CAD | Print | Fit |
| --- | --- | --- | --- |
| Centred | [STEP](gl5528-holder.step) | [STL](gl5528-holder.stl) | Straight leads, smaller tube bases |
| Offset | [STEP](gl5528-holder-offset.step) | [STL](gl5528-holder-offset.stl) | Original screen profile, formed leads |

![Centred holder and panel edge](gl5528-holder.png)

## Dimensions and placement

All dimensions are in millimetres. Place the origin at the midpoint of the R5 pad pair on the front of the PCB, at (128, 32.5) in [front panel coordinates](../nexnclock-front.dxf). +Y points toward the top edge of the board and +Z toward the viewer.

| Feature | Value |
| --- | --- |
| Floor / screen thickness | 0.40 / 0.60 |
| Solid base height / total screen height above PCB | 3.00 / 10.00 |
| Pocket diameter / distance across flats / depth | 5.50 / 4.70 / 2.60 |
| Two circular lead holes | Ø1.10 on 3.00 pitch, X = ±1.50, Y = 0 |
| Overall X × Y × Z, centred | 12.95 × 6.30 × 10.00 |
| Overall X × Y × Z, offset | 12.95 × 6.73 × 10.00 |

The pocket follows the [GL5528 drawing](https://www.tinytronics.nl/product_files/000759_GL5528-datasheet.pdf) with 0.20 nominal clearance per side. Both versions clear the panel cutout in CAD. The top of the base touches the underside of the panel at Z = 3.00.

## Trial fit

**Centred** keeps the pocket at the R5 midpoint. The shield wraps around the lower edge of the pocket and rejoins the original arcs on both sides. It overlaps the nominal glass envelope in the Altium IN-12A model by about 0.82 near each shoulder. Check the actual tubes with the empty holder before soldering.

**Offset** retains the original screen and shifts the pocket 1.10 toward the top edge. The back extends 0.55 beyond the front panel. The round holes remain aligned with R5. Form the leads to reach the holes and check sensor height before assembly. Nominal minimum gaps are 0.040 to the glass and 0.038 to the panel cut edge.

Print bottom down in opaque matte black material without supports. For fully dense sides, set the slicer to 100% infill. Check both bores and the continuous 0.60 screen in the layer preview. Dry-fit without loading the glass. Physical fit and light attenuation have not been tested.

To regenerate both STEP and STL pairs, install the Python package `gmsh==5.0.0` and run [build.py](build.py) with Python 3.
