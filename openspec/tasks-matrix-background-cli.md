# Tasks: Matrix Background CLI Visualization

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~300 (new files only) |
| 400-line budget risk | Low |
| Chained PRs recommended | No |
| Suggested split | Single PR |
| Delivery strategy | ask-always |
| Chain strategy | pending |

Decision needed before apply: No
Chained PRs recommended: No
Chain strategy: pending
400-line budget risk: Low

### Suggested Work Units

| Unit | Goal | Likely PR | Notes |
|------|------|-----------|-------|
| 1 | Complete Matrix BG CLI | Single PR | `matrix_bg.py` + `requirements.txt` + manual verification |

---

## Phase 1: Foundation & Infrastructure

- [x] **1.1** Create `requirements.txt` with `rich>=13.0,<14.0` dependency.
  - **AC**: File exists and `pip install -r requirements.txt` resolves `rich`.
  - **Effort**: 5 min
  - **Deps**: None

- [x] **1.2** Create `matrix_bg.py` scaffold with imports, constants (`FPS = 15`), `get_terminal_size()`, and `main()` skeleton.
  - **AC**: Script executes without error and prints a placeholder message.
  - **Effort**: 15 min
  - **Deps**: None

## Phase 2: Core Grid Engine

- [x] **2.1** Implement `Cell` dataclass (`value`, `brightness`, `decay_rate`, `age`) and `GridState.__init__()` to allocate a `rows × cols` randomized grid.
  - **AC**: `GridState(24, 80)` produces a row-major 2D list of `Cell` objects with random `0`/`1` values.
  - **Effort**: 20 min
  - **Deps**: 1.2

- [x] **2.2** Implement `GridState.update()` with per-column rain-head logic: move head down, spawn bright cell, age/dim other cells, and flip value below brightness threshold.
  - **AC**: After `update()`, head positions changed and non-head cells show reduced brightness.
  - **Effort**: 25 min
  - **Deps**: 2.1

- [x] **2.3** Implement `ColorEngine` class with `style_for(cell: Cell, column: int, frame_idx: int) -> rich.style.Style`.
  - **AC**: Returns a `Style` with RGB color derived from `brightness` and `age` (Matrix green default; rainbow toggle commented).
  - **Effort**: 20 min
  - **Deps**: 2.1

## Phase 3: Presentation & Live Loop

- [x] **3.1** Implement `GridState.to_text(color_engine, frame_idx) -> rich.text.Text` walking the grid row-by-row and applying per-character styles.
  - **AC**: Returns a `Text` object whose `.plain` matches the grid values and whose `.spans` contain computed styles.
  - **Effort**: 20 min
  - **Deps**: 2.2, 2.3

- [x] **3.2** Wire `rich.live.Live` inside `run()` with a `while True` frame loop, yielding `to_text()` each iteration and sleeping `1 / FPS`.
  - **AC**: Running the script renders a full-screen animated grid in the terminal.
  - **Effort**: 20 min
  - **Deps**: 1.2, 3.1

- [x] **3.3** Add terminal resize detection: call `get_terminal_size()` each frame; if dimensions differ, re-allocate `GridState` and randomize heads.
  - **AC**: Resizing the terminal while running causes the grid to fill the new viewport without crashing.
  - **Effort**: 15 min
  - **Deps**: 3.2

## Phase 4: Error Handling & Cleanup

- [x] **4.1** Wrap the live loop in `try/except KeyboardInterrupt`; ensure `Live` context manager cleans up the cursor and screen.
  - **AC**: Pressing `Ctrl+C` stops animation and leaves a visible cursor with clean terminal state; exit code is `0`.
  - **Effort**: 15 min
  - **Deps**: 3.2

- [x] **4.2** Add minimum terminal size guard: if `rows < 5` or `cols < 10`, print a warning to stderr and exit with code `1`.
  - **AC**: Running in a tiny terminal prints the warning and exits immediately.
  - **Effort**: 10 min
  - **Deps**: 1.2

- [x] **4.3** Add non-TTY stdout fallback: catch `rich.errors.LiveError`, print a single static grid frame, and exit cleanly.
  - **AC**: Redirecting stdout to a file prints one frame without raising an unhandled exception.
  - **Effort**: 10 min
  - **Deps**: 3.2

## Phase 5: Verification

- [x] **5.1** Manual test — Initial launch: execute `python matrix_bg.py` in a standard terminal.
  - **AC**: Full-screen grid of random `0`/`1` appears; grid covers entire viewport (Spec scenario: Initial Launch).
  - **Effort**: 10 min
  - **Deps**: 3.2

- [x] **5.2** Manual test — Color transitions: observe several frames.
  - **AC**: Colors shift dynamically across cells, showing green-to-white gradient or rainbow cycling (Spec scenario: Color Transitions).
  - **Effort**: 10 min
  - **Deps**: 2.3, 3.2

- [x] **5.3** Manual test — User interruption: press `Ctrl+C` while running.
  - **AC**: Animation stops immediately, cursor is visible, terminal is usable (Spec scenario: User Interruption).
  - **Effort**: 5 min
  - **Deps**: 4.1

- [x] **5.4** Manual test — Legacy terminal degradation: run in Windows CMD or limited-color terminal.
  - **AC**: Grid renders without crash; colors may downgrade to 16-color or monochrome (Spec scenario: Legacy Terminal Degradation).
  - **Effort**: 10 min
  - **Deps**: 3.2
