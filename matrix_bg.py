import os
import sys
import time
import random
import colorsys
from dataclasses import dataclass

from rich.live import Live
from rich.text import Text
from rich.style import Style
from rich.color import Color
from rich.errors import LiveError

FPS = 15
MIN_ROWS = 5
MIN_COLS = 10


@dataclass
class Cell:
    value: str
    brightness: float
    decay_rate: float
    age: int


class GridState:
    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        self.cells: list[list[Cell]] = []
        self.head_positions: list[int] = []

        for c in range(cols):
            head_y = random.randint(0, rows - 1) if rows > 0 else 0
            self.head_positions.append(head_y)

        for r in range(rows):
            row: list[Cell] = []
            for c in range(cols):
                head_y = self.head_positions[c]
                dist = (r - head_y) % rows if rows > 0 else 0
                brightness = max(0.0, 1.0 - dist * 0.15)
                decay = random.uniform(0.05, 0.15)
                age = dist
                val = random.choice(["0", "1"])
                row.append(Cell(value=val, brightness=brightness, decay_rate=decay, age=age))
            self.cells.append(row)

    def update(self) -> None:
        rows = self.rows
        cols = self.cols
        for c in range(cols):
            old_head = self.head_positions[c]
            new_head = (old_head + 1) % rows if rows > 0 else 0
            self.head_positions[c] = new_head

            for r in range(rows):
                cell = self.cells[r][c]
                dist_from_head = (r - new_head) % rows if rows > 0 else 0
                if dist_from_head == 0:
                    cell.value = random.choice(["0", "1"])
                    cell.brightness = 1.0
                    cell.age = 0
                else:
                    cell.age += 1
                    cell.brightness -= cell.decay_rate
                    if cell.brightness < 0.0:
                        cell.brightness = 0.0
                    if cell.brightness < 0.2 and random.random() < 0.1:
                        cell.value = "1" if cell.value == "0" else "0"

    def to_text(self, color_engine, frame_idx: int) -> Text:
        text = Text()
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.cells[r][c]
                style = color_engine.style_for(cell, c, frame_idx)
                text.append(cell.value, style=style)
            if r < self.rows - 1:
                text.append("\n")
        return text


class ColorEngine:
    def style_for(self, cell: Cell, column: int, frame_idx: int) -> Style:
        brightness = cell.brightness
        age = cell.age

        if brightness > 0.8:
            factor = (brightness - 0.8) / 0.2
            r = int(255 * factor)
            g = 255
            b = int(255 * factor)
        elif brightness > 0.5:
            factor = (brightness - 0.5) / 0.3
            r = 0
            g = int(136 + 119 * factor)
            b = 0
        elif brightness > 0.2:
            factor = (brightness - 0.2) / 0.3
            r = 0
            g = int(51 + 85 * factor)
            b = 0
        else:
            factor = brightness / 0.2
            r = 0
            g = int(17 + 34 * factor)
            b = 0

        if brightness < 0.1 and random.random() < 0.05:
            g += 30
            if g > 255:
                g = 255

        color = Color.from_rgb(r, g, b)
        return Style(color=color)

        # Rainbow cycling toggle (optional)
        # hue = ((frame_idx * 2) + (column * 5)) % 360
        # sat = max(0.0, 1.0 - age * 0.02)
        # val = max(0.0, brightness)
        # r_f, g_f, b_f = colorsys.hsv_to_rgb(hue / 360.0, sat, val)
        # return Style(color=Color.from_rgb(int(r_f * 255), int(g_f * 255), int(b_f * 255)))


def get_terminal_size() -> tuple[int, int]:
    try:
        size = os.get_terminal_size(sys.stdout.fileno())
        return size.lines, size.columns
    except (OSError, ValueError):
        return 24, 80


def run(initial_rows: int, initial_cols: int) -> None:
    rows, cols = initial_rows, initial_cols
    grid = GridState(rows, cols)
    color_engine = ColorEngine()
    frame_idx = 0

    try:
        with Live(refresh_per_second=FPS, screen=True) as live:
            while True:
                new_rows, new_cols = get_terminal_size()
                if new_rows != rows or new_cols != cols:
                    rows, cols = new_rows, new_cols
                    if rows < MIN_ROWS or cols < MIN_COLS:
                        continue
                    grid = GridState(rows, cols)
                    color_engine = ColorEngine()

                grid.update()
                text = grid.to_text(color_engine, frame_idx)
                live.update(text)
                frame_idx += 1
                time.sleep(1.0 / FPS)
    except KeyboardInterrupt:
        pass
    except LiveError:
        from rich.console import Console

        console = Console(file=sys.stdout)
        grid.update()
        text = grid.to_text(color_engine, frame_idx)
        console.print(text)
        sys.exit(0)


def main() -> None:
    rows, cols = get_terminal_size()
    if rows < MIN_ROWS or cols < MIN_COLS:
        print(
            f"Warning: terminal too small ({rows}x{cols}); minimum is {MIN_ROWS}x{MIN_COLS}.",
            file=sys.stderr,
        )
        sys.exit(1)
    run(rows, cols)


if __name__ == "__main__":
    main()
