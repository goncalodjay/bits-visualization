# Proposal: Matrix Background CLI Visualization

## Intent

Create a standalone CLI script that renders a full-screen, continuously refreshing grid of random binary digits (0/1) with dynamic colors, producing a "Matrix rain" visual effect. This solves the need for an engaging terminal-based background animation without external media players.

## Scope

### In Scope
- Single Python CLI script (`matrix_bg.py`)
- Full-screen grid sized to terminal dimensions
- Random 0/1 generation with per-cell or per-column color cycling
- Smooth refresh loop using `rich.live.Live`
- Graceful exit on Ctrl+C with terminal cleanup
- Cross-platform support (Windows primary, Linux/macOS compatible)
- `requirements.txt` with `rich` dependency

### Out of Scope
- Audio, mouse input, or interactive controls
- Configuration files or CLI argument parsing (hardcoded parameters for v1)
- Packaging as executable (pyinstaller, etc.)

## Capabilities

### New Capabilities
- `matrix-background-render`: Generates and animates the full-screen binary grid with color transitions.

### Modified Capabilities
- None

## Approach

Use Python 3.8+ with the `rich` library. `rich.live.Live` will drive the animation loop, and `rich.style.Style` will apply per-cell color gradients.

Algorithm sketch:
1. Detect terminal size via `os.get_terminal_size()`.
2. Initialize a 2D grid of random `0`/`1` characters.
3. Each frame, update cell values and/or shift columns to simulate movement.
4. Apply color gradients (e.g., green-to-white "Matrix" style or multi-color cycling).
5. Target ~10–30 FPS with a configurable frame delay (`time.sleep`).
6. Wrap the live loop in a context manager and `try/except KeyboardInterrupt` for clean shutdown.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `matrix_bg.py` | New | Main CLI script delivering the visualization |
| `requirements.txt` | New | Single dependency: `rich` |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Legacy Windows terminal poor color/performance | Med | `rich` auto-detects and degrades; recommend Windows Terminal |
| High CPU usage on large grids | Low | Cap grid to terminal size; configurable frame delay |
| Abrupt exit leaves terminal dirty | Low | `Live` context manager + `KeyboardInterrupt` handler |

## Rollback Plan

Delete `matrix_bg.py` and `requirements.txt`. No other files are modified, so rollback is trivial.

## Dependencies

- Python 3.8+
- `rich` (installable via `pip install rich`)

## Success Criteria

- [ ] `python matrix_bg.py` runs without errors on Windows.
- [ ] Displays a full-screen grid of 0/1 characters.
- [ ] Colors change dynamically over time.
- [ ] Grid refreshes consistently with apparent movement.
- [ ] Clean exit on Ctrl+C without garbled terminal state.

## Estimated Effort / Complexity

**Low** — single-file script, one external dependency, well-understood stack. Estimated **1–2 hours**.
