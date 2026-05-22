# SDD Exploration: Matrix Background CLI Visualization

## 1. Current Codebase State

- **Project root**: `C:\Proyectos\bits-visualization`
- **Contents**: Empty workspace. Only `.atl/skill-registry.md` and its cache file exist.
- **No stack detected**: No `package.json`, `requirements.txt`, `Cargo.toml`, `go.mod`, or source files present.
- **Git status**: Not a git repository.
- **Platform constraint**: Windows (`win32`). Terminal capabilities depend on whether the user runs modern Windows Terminal, legacy `cmd.exe`, or PowerShell.

## 2. Recommended Stack

**Primary recommendation: Python + `rich`**

### Justification
- **Windows-native compatibility**: Unlike `curses`, which has poor and buggy Windows support, `rich` works out-of-the-box on Windows Terminal, PowerShell, and even legacy cmd.exe (with graceful color degradation).
- **Live display**: `rich.live.Live` is purpose-built for continuously refreshing CLI output, which matches the requirement of moving, changing 0/1 numbers.
- **Color handling**: `rich` supports 256-color and truecolor palettes, handles automatic terminal capability detection, and provides elegant APIs for styling individual characters/cells.
- **Zero build step**: A single `.py` file can be executed directly with `python script.py`. No transpilation, bundling, or dependency locking complexity for a visualization script.
- **Lightweight dependency**: Only one external package (`rich`) is needed.
- **Readable prototyping**: Python syntax is concise for randomized grid generation and color interpolation logic.

## 3. Key Libraries and Approaches Considered

| Stack / Library | Verdict | Reasoning |
|-----------------|---------|-----------|
| **Python + `rich`** | **Recommended** | Best balance of Windows support, color control, live refresh, and simplicity. |
| Python + `curses` | Not recommended | `windows-curses` is poorly maintained and historically unstable on Windows. Legacy cmd.exe support is especially weak. |
| Node.js + `blessed` | Not recommended | Project is effectively unmaintained. Windows compatibility has known issues with resize events and color support. |
| Node.js + `ink` | Viable alternative | Good cross-platform support, but introduces React/JSX mental overhead and a build step (`npm install`, possible bundler) for a simple script. Over-engineered for a single-file visualization. |
| Go + `bubbletea` | Viable alternative | Excellent performance and cross-platform support, but requires Go toolchain installation and introduces more boilerplate (Model, Update, View) for a simple matrix effect. Better suited if the project grows into a larger TUI application later. |
| Rust + `ratatui` + `crossterm` | Viable alternative | Great performance and Windows support via `crossterm`, but Rust compile times and borrow-checker complexity are unnecessary for a quick visualization script. |

### Recommended approach details
- Use `rich.live.Live` with a `Table` or `Text` grid rendered on each frame.
- Generate a 2D grid of random `0`/`1` characters.
- Animate by shifting columns/rows or randomizing cell values each frame.
- Apply RGB color gradients (e.g., green-to-white "Matrix" style or multi-color cycling) using `rich.style.Style`.
- Target refresh rate: ~10-30 FPS depending on grid size and terminal performance.

## 4. Risks and Constraints

| Risk | Impact | Mitigation |
|------|--------|------------|
| **Legacy Windows terminal** | Colors may downgrade to 16 colors or none; Unicode box-drawing might fail. | `rich` auto-detects terminal capabilities and degrades gracefully. Recommend running in Windows Terminal for best results. |
| **Python runtime not installed** | Blocking | The script requires Python 3.8+. Most dev environments have it; otherwise, user must install from python.org. |
| **High refresh rate + large grid** | CPU usage spikes; flickering on slow terminals. | Cap grid size to terminal dimensions (`os.get_terminal_size`). Add a configurable sleep/frame delay (e.g., `time.sleep(0.05)`). |
| **Cross-platform distribution** | If the user later wants to share the script on Linux/macOS, `rich` still works, but curses-based alternatives would break. | `rich` is already the most portable choice. |
| **Signal handling (Ctrl+C)** | Abrupt exit may leave terminal in a dirty state. | Use `Live` context manager; it handles cleanup on exit. Add a `try/except KeyboardInterrupt` for extra safety. |

## 5. Next Recommended Phase

**Phase: Prototype / Proof-of-Concept**

1. **Initialize Python environment**: Create a `requirements.txt` with `rich`.
2. **Create `matrix_bg.py`**: A single script that:
   - Detects terminal size.
   - Generates a grid of random `0`/`1` characters.
   - Refreshes the grid inside a `rich.live.Live` loop.
   - Cycles colors per cell or column.
   - Shifts/scrambles numbers to create "movement."
3. **Validate on target terminal**: Run the script in the user's actual Windows terminal to confirm color support, performance, and visual effect.
4. **Refine**: Tune grid density, refresh rate, and color palette based on visual feedback.

**Success criteria for prototype**:
- Runs with `python matrix_bg.py` without errors.
- Displays a full-screen grid of 0/1.
- Colors change over time.
- Numbers appear to move or refresh consistently.
- Clean exit on `Ctrl+C`.

---

*Artifact created by sdd-explore sub-agent.*
*Topic key: `sdd/matrix-background-cli-visualization/explore`*
