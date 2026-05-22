# Design: Matrix Background CLI Visualization

> **Change**: matrix-background-cli-visualization  
> **Project**: bits-visualization  
> **Status**: SDD Design Phase  
> **Date**: 2026-05-22

---

## 1. Architecture / Component Diagram

The design is intentionally monolithic for a single-file script, but logically decomposed into three layers:

```
┌──────────────────────────────────────────────┐
│  Presentation Layer  │  Rich Live Console     │
│  (rich.live.Live)    │  + rich.text.Text      │
├──────────────────────────────────────────────┤
│  Grid Engine         │  GridState, Cell,       │
│  (matrix_bg.py)      │  ColorEngine            │
├──────────────────────────────────────────────┤
│  Platform Adapter    │  os.get_terminal_size() │
│  (stdlib)            │  signal/atexit hooks    │
└──────────────────────────────────────────────┘
```

- **Platform Adapter**: Detects terminal dimensions and handles resize / cleanup.
- **Grid Engine**: Holds the 2D cell matrix and color timing state. Updates per frame.
- **Presentation Layer**: Converts the grid into a `rich.text.Text` object and hands it to `rich.live.Live` for atomic screen redraw.

---

## 2. Data Structures

### 2.1 `Cell` (NamedTuple or dataclass)
```python
@dataclass
class Cell:
    value: str          # "0" or "1"
    brightness: float   # 0.0 -> 1.0, drives color intensity
    decay_rate: float   # How fast brightness fades per frame
    age: int            # Frames since last "birth" (for trail effects)
```

### 2.2 `GridState`
```python
class GridState:
    rows: int
    cols: int
    cells: list[list[Cell]]   # row-major 2D array
    head_positions: list[int] # per-column "rain head" y-index
```

- **Row-major** layout matches terminal cursor order and is cache-friendly.
- `head_positions` stores the leading edge of each falling column so we can simulate rain without regenerating the entire grid each frame.

---

## 3. Algorithm / Flow

### 3.1 Lifecycle

```
┌──────────┐     ┌──────────────┐     ┌──────────────┐
│  START   │────▶│   __main__   │────▶│  setup_grid  │
└──────────┘     └──────────────┘     └──────────────┘
                                              │
                                              ▼
                                       ┌──────────────┐
                                       │  with Live() │
                                       └──────────────┘
                                              │
                     ┌────────────────────────┘
                     ▼
            ┌─────────────────┐
            │  render_frame() │  ◄──────┐
            └─────────────────┘         │
                     │                  │
                     ▼                  │ delay
            ┌─────────────────┐         │
            │  update_grid()  │─────────┘
            └─────────────────┘
                     │
        (KeyboardInterrupt) ──▶│  cleanup  │──▶  EXIT
```

### 3.2 Frame Loop Details

1. **Init**
   - Query terminal size `(rows, cols)`.
   - Allocate `rows × cols` grid of random 0/1.
   - Initialize each column with a random `head_position` and staggered `age` to avoid synchronized vertical lines.

2. **Update** (per frame, ~15–30 FPS)
   - For each column:
     - Move `head_position` down by 1 (wrap to top).
     - Spawn a new bright `Cell` at the new head.
     - Age every other cell in the column; dim brightness via `decay_rate`.
   - If brightness falls below a threshold, randomly flip `value` (0 ↔ 1) to add ambient noise.

3. **Render**
   - Walk the grid row-by-row.
   - For each cell, compute an RGB color based on `age` and `brightness`.
   - Append styled character to a `rich.text.Text` line.
   - Yield the complete `Text` object to `Live`.

4. **Delay**
   - `time.sleep(1 / target_fps)`.

---

## 4. File Structure and Module Responsibilities

```
C:\Proyectos\bits-visualization
├── matrix_bg.py              (NEW) — Entire visualization engine
├── requirements.txt          (NEW) — Dependency manifest
└── openspec
    ├── proposal-matrix-background-cli.md
    └── design-matrix-background-cli.md   (this file)
```

### `matrix_bg.py` — Responsibilities

| Function / Class | Responsibility |
|------------------|----------------|
| `main()` | Entry point; orchestrates setup → live loop → teardown. |
| `get_terminal_size() -> (rows, cols)` | Wraps `os.get_terminal_size()` with fallback minimums. |
| `Cell` dataclass | Immutable-ish record for per-cell state. |
| `GridState` | Owns the 2D array and column heads; exposes `update()` and `to_text()`. |
| `ColorEngine` | Maps `brightness` and `age` → `rich.style.Style` (RGB). |
| `run()` | Context manager for `rich.live.Live`; handles `KeyboardInterrupt`. |

> **Design decision**: Single-file script. No internal package/module split because scope is trivial and user explicitly excluded CLI argument parsing or config files.

---

## 5. Color Strategy

We implement a **Matrix-green trail** effect with an optional **multi-color cycling** mode (commented toggle).

### 5.1 Matrix Green (default)
- **Head**: bright white-green (`#ffffff` → `#aaffaa`).
- **Trail**: fades through `#00ff00` → `#008800` → `#003300`.
- **Tail / ambient**: very dim `#001100`, occasionally flickering.

### 5.2 Rainbow Cycling (optional toggle)
- Base hue rotates each frame (`hue = (frame_idx * 2) % 360`).
- Per-cell hue offset = `column_index * 5`.
- Saturation drops with `age`, lightness drops with `decay`.

### 5.3 Implementation
- `colorsys.hsv_to_rgb` converts HSV → RGB.
- `rich.color.Color.from_rgb(r, g, b)` builds the color.
- `rich.style.Style(color=...)` is attached per-character inside `Text`.

---

## 6. Error Handling and Edge Cases

| Scenario | Handling |
|----------|----------|
| **Terminal too small** (< 5 rows or < 10 cols) | Print a warning and exit with code `1`. Do not attempt to render. |
| **Terminal resized during run** | Detected via `os.get_terminal_size()` each frame. Re-allocate grid with new dimensions and randomize heads to avoid artifacts. |
| **Legacy Windows terminal** | `rich` auto-downgrades truecolor → 256-color → 16-color. We do not special-case; library handles it. |
| **Ctrl+C / SIGINT** | `KeyboardInterrupt` caught in `main()`. `Live` context manager ensures cursor is restored and screen is cleared. |
| **High CPU** | Frame delay via `time.sleep` always caps the loop. No background threads. |
| **Non-TTY stdout** | `rich.live.Live` raises `LiveError` if stdout is not a terminal. Catch and print a static single-frame grid, then exit cleanly. |

---

## 7. Dependencies and Versions

| Package | Version Constraint | Justification |
|---------|-------------------|---------------|
| Python  | `>=3.8`           | Walrus operator not required; 3.8 is minimum for dataclasses + f-string debug, and widely available. |
| rich    | `>=13.0,<14.0`    | `Live` + `Text` + truecolor styling stable API. 13.x covers current LTS distributions. |

No other third-party libraries. Standard library modules used:
- `os`, `sys`, `time`, `random`, `colorsys`, `dataclasses`, `signal`

---

## Appendix: Performance Budget

- **Target FPS**: 15–30 (configurable via `FPS = 15` constant).
- **Max grid**: terminal size (typically ≤ 120 cols × 60 rows = 7 200 cells).
- **Per-frame cost**: `O(rows × cols)` for grid walk + `O(cols)` for head updates. At 7 200 cells, Python loop cost is negligible with `time.sleep` bottleneck.

---

*End of Design Document*
