"""Lisp drawing commands: required Tkinter GUI and explicit SVG file backend."""
from pathlib import Path
import re

class Graphics:
    def __init__(self):
        self.width, self.height, self.background = 640, 400, '#071025'
        self.stars = []

    @staticmethod
    def color(value):
        if not isinstance(value, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', value):
            raise ValueError('Color must have format #RRGGBB')
        return value

    def canvas(self, width, height, background):
        if not isinstance(width, int) or not isinstance(height, int) or not (1 <= width <= 2000 and 1 <= height <= 2000):
            raise ValueError('Canvas dimensions must be integers in [1, 2000]')
        self.width, self.height = width, height
        self.background = self.color(background)
        self.stars.clear()

    def star(self, x, y, radius, color):
        if not all(isinstance(v, (int, float)) for v in (x, y, radius)) or radius <= 0:
            raise ValueError('Invalid star coordinates/radius')
        self.stars.append((x, y, radius, self.color(color)))

    def install(self, env):
        env.update({'canvas': self.canvas, 'star': self.star})

    def save_svg(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' %
                 (self.width, self.height, self.width, self.height),
                 '<rect width="100%%" height="100%%" fill="%s"/>' % self.background]
        for x, y, radius, color in self.stars:
            lines.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (x, y, radius, color))
        lines.append('</svg>')
        path.write_text('\n'.join(lines), encoding='utf-8')

    def show(self):
        try:
            import tkinter as tk
            root = tk.Tk()
        except (ImportError, RuntimeError) as exc:
            raise RuntimeError('Tkinter unavailable. Use --headless, or install Tkinter for this Python. ' + str(exc))
        except Exception as exc:
            raise RuntimeError('Cannot open Tk window. Use --headless in a text terminal. ' + str(exc))
        root.title('Practice 3 — Lisp starry sky')
        canvas = tk.Canvas(root, width=self.width, height=self.height,
                           bg=self.background, highlightthickness=0)
        canvas.pack()
        for x, y, radius, color in self.stars:
            canvas.create_oval(x-radius, y-radius, x+radius, y+radius, fill=color, outline='')
        root.bind('<Escape>', lambda event: root.destroy())
        root.mainloop()
