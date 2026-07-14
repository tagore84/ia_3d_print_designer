# Test Fasteners Part Design

This part is designed to serve as a verification and calibration plate for the new `framework` fasteners library. It generates:
1. A standard M10 bolt (printed bolt).
2. A standard M10 nut (printed nut).
3. A solid block with:
   - A threaded M10 hole (`make_threaded_hole`).
   - A captive M5 nut slot (`make_captive_nut_slot`).
   - A heat-set M3 insert hole (`make_heatset_insert_hole`).

## Print Orientation
- The bolt is printed vertically on its head.
- The nut is printed flat on the print bed.
- The block is printed flat on the print bed.

## Critical Dimensions & Tolerances
- Bolt Nominal Diameter: 10 mm.
- Bolt Radial Clearance: 0.10 mm (yielding a thread outer diameter of 9.80 mm).
- Nut Nominal Diameter: 10 mm.
- Nut Radial Clearance: 0.15 mm.
- Threaded Hole Nominal Diameter: 10 mm, clearance 0.15 mm.
- Captive Nut Slot Size: M5, clearance 0.20 mm.
- Heat-set Insert: M3, tolerance 0.15 mm.
