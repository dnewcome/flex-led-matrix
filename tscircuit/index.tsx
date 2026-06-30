import { WS2812B_2020 } from "./imports/WS2812B_2020"
import { CL05B104KO5NNNC } from "./imports/CL05B104KO5NNNC"

// Baseline flex LED panel: 8x32 = 256 addressable pixels, 5 mm pitch, 160 x 40 mm.
// Real JLCPCB parts (WS2812B-2020 C965555 + 100nF 0402 C1525) with true footprints
// and 3D models — this generates the actual PCBA, for a 3D view via `tsci export -f glb`.
const ROWS = 8
const COLS = 32
const PITCH = 5
const W = COLS * PITCH
const H = ROWS * PITCH

export default () => (
  <board width={`${W}mm`} height={`${H}mm`}>
    {Array.from({ length: ROWS * COLS }).flatMap((_, i) => {
      const r = Math.floor(i / COLS)
      const c = i % COLS
      const x = c * PITCH + PITCH / 2 - W / 2
      const y = r * PITCH + PITCH / 2 - H / 2
      // pin schematic coords too, so the schematic auto-layout solver has nothing to solve
      return [
        <WS2812B_2020 key={`d${i}`} name={`D${i + 1}`}
          pcbX={`${x}mm`} pcbY={`${y}mm`} schX={c * 3} schY={r * 3} />,
        <CL05B104KO5NNNC key={`c${i}`} name={`C${i + 1}`}
          pcbX={`${x}mm`} pcbY={`${y - 1.9}mm`} schX={c * 3} schY={r * 3 - 1.2} />,
      ]
    })}
  </board>
)
