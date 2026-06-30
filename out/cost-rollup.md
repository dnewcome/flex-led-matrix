# Baseline cost rollup — qty 100 (JLC Economic PCBA model)

**Authoritative number comes from JLC's quote tool** (upload bom/cpl, type fab params).
This is the expectation-setting estimate from published JLC rates.

Panel: 8x32 = 256 px, 160x40 mm, pitch 5.0 mm.
Joints/panel: 1536  (256x4 LED + 256x2 cap + 0x3 conn)

## One-time (NRE)
| Item | $ |
|---|---|
| Setup + stencil | 33.77 |
| Feeders (extended parts) | 3.06 |
| FPC fixtures (2 x $24.63) | 49.26 |
| **NRE total** | **86.09** |

## Per board (recurring)
| Item | $/board |
|---|---|
| LEDs (256 x $0.0709) | 18.15 |
| Caps (256 x $0.0015) | 0.38 |
| Connectors | 0.00 |
| Assembly (1536 joints x $0.00132) | 2.03 |
| Flex fab (est) | 1.45 |
| Post-SMT stiffener | 0.000 |
| **Per-board recurring** | **22.01** |

## Total
| | |
|---|---|
| NRE + 100 x recurring | **$2287** |
| **Per board (amortized)** | **$22.87** |
| LED share of per-board | **82%** |

### Cost levers (most → least impact)
1. **LED unit price dominates (~82%).** A cheaper compatible part (clone ~$0.02-0.03)
   saves ~$12/board. This is the lever.
2. **Flex fab area** — pitch/package set board area; smaller = cheaper fab (but LED count fixed at 256).
3. **Cap sharing** (cap_ratio 2-4) saves only ~$0.29/board — noise. Keep 1:1 for robustness.
