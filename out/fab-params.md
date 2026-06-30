# JLCPCB PCB instant-quote inputs — baseline panel

Type these into https://cart.jlcpcb.com/quote (Flexible PCB). No Gerber needed for the price.

| Field | Value |
|---|---|
| Base material | **Flex** (polyimide) |
| Dimensions | **160.0 x 40.0 mm** |
| Layers | 2 |
| Quantity | 100 |
| Coverlay | both sides (yellow) |
| Stiffener | FR4, 2x small pads under registration holes (keep < 4 to avoid surcharge) |
| Surface finish | ENIG (keep ENIG area < 30% to avoid surcharge) |
| Copper weight | 1 oz (revisit — power rails may want 2 oz; see cost-rollup) |
| Min hole | 2.0 mm (registration NPTH) |

Pixels: 8 x 32 = 256, pitch 5.0 mm, edge margin 2.5 mm.
For SMT assembly cost, also upload `bom.csv` + `cpl.csv` (PCBA add-on).
