# GL5528 holder for R5 · Nexnclock One rev 1.0

[STEP for CAD](gl5528-holder.step) · [STL for printing](gl5528-holder.stl) · [Python source](build.py)

The open pocket lets the sensor see through the front panel. The curved shield runs between the panel cutout and the glass of NIXIE1 and NIXIE2 to block light from the LED backlight.

![Holder and front panel fit](gl5528-holder.png)

## Dimensions and placement

All dimensions are in millimetres. Place the origin at the midpoint of the R5 pad pair on the front of the PCB, at (128, 32.5) in [front panel coordinates](../nexnclock-front.dxf). +Y points toward the top edge of the board and +Z toward the viewer.

| Feature | Value |
| --- | --- |
| Floor / nominal wall thickness | 0.40 / 0.60 |
| Rim / shield height above PCB | 3.00 / 10.00 |
| Pocket diameter / distance across flats / depth | 5.50 / 4.70 / 2.60 |
| Lead slot width / length / pitch | 1.15 / 2.25 / 3.00 |
| Pocket centre relative to R5 | (0, +1.10) |
| Overall X × Y × Z | 12.95 × 6.73 × 10.00 |

The pocket follows the [GL5528 drawing](https://www.tinytronics.nl/product_files/000759_GL5528-datasheet.pdf) with 0.20 nominal clearance per side. Centring the pocket on the holes would put the wall inside the glass envelope. The offset leaves the upper rim 0.55 beyond the top edge of the acrylic. Form the leads to return to the pad centres through the slots. Check that the body seats flat and the leads clear the underside of the panel before soldering.

## Trial fit

The STEP was checked against the embedded IN-12A geometry in the rev 1.0 display PcbDoc and the front DXF. Nominal minimum clearances are **0.040 to each tube** and **0.038 to the cut edge**. The rim touches the panel at Z = 3.00. These gaps leave very little allowance for manufacturing variation. Physical fit and light attenuation have not been tested.

Print the flat bottom on the bed in opaque matte black material without supports. Check the slicer preview for a continuous 0.60 wall and open lead slots. Dry-fit the empty holder with the tubes and panel first. Do not force the panel against the glass. Check that the bent leads fit within the available height. Compare the sensor readings with the LEDs on and off at constant room lighting.

To regenerate the STEP and STL, install the Python package `gmsh==5.0.0` and run `python build.py`. The drawing shows the original dimensions. Recheck fit after any parameter changes.
