# Panel cradles for ESP32 devkits and small modules

Snap-in holders for boards with no mounting holes. The board pushes down between two flexing side walls with small
lips, rests on two ribs (clear of the header pins underneath) and stops against a closed end; the connector end is
open for USB and cables. Two countersunk ears take #6 / M4 screws into a panel, and a pair of slots in the
connector-end ear takes a cable tie for strain relief. Prints flat, no supports, PLA is fine.

| Board | Status | Cradle size | Files |
|---|---|---|---|
| ESP32-S3-DevKitC-1 (62.74 x 25.4 mm, pins down) | built | 84.7 x 29.1 x 14.8 mm, 1 h 02 m, 12 g PLA | `out/esp32-s3-devkitc-1.stl`, `.step` |
| Fuel-sender ESP32 board | needs measurements | | |
| SN65HVD230 CAN module | needs measurements | | |
| 12 V to 5 V buck converter | needs measurements | | |

To add a board, fill in its entry in `BOARDS` in `board_cradle.py`: length (along the connector axis), width, PCB
thickness, the clearance it needs underneath (8.5-9 mm for male headers soldered pins-down, about 2 mm for a bare
module), where support ribs can go without hitting anything underneath, and which end has the connectors. Then run
`freecadcmd board_cradle.py`.

The ESP32-S3-DevKitC-1 size comes from Espressif's PCB drawing. Its underside is clear between the two header rows,
which is where the ribs sit.
