"""桌面小猫的主窗口：透明无边框、随机走动、拖拽、点击说话、位置记忆。"""

import random
import time
import tkinter as tk
from tkinter import Menu, font as tkfont

from . import sprite
from .state import load_state, save_state

# ---- 界面参数 ----
WINDOW_W = 200
WINDOW_H = 210
SCALE = 6                                   # 每个像素放大 6 倍，猫约 96 x 96
SPRITE_W = sprite.WIDTH * SCALE
CAT_LEFT = (WINDOW_W - SPRITE_W) // 2
CAT_TOP = WINDOW_H - SPRITE_W - 10
BG_KEY = "#ff00ff"                          # 透明色键，素材里不能出现该颜色

# ---- 行为参数 ----
TICK_MS = 60                                # 主循环间隔
SPEED = 3                                   # 每次移动的像素
DIRECTIONS = [(-1, 0), (1, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)]

LINES = [
    "喵～今天也要加油鸭！",
    "陪我玩一会儿嘛~",
    "别走开，我在偷偷看你。",
    "刚刚好像有一只蝴蝶飞过！",
    "你专注的样子真好看。",
    "喵呜～要不要摸摸头？",
    "今天喝够水了吗？",
    "盯屏幕太久啦，休息一下眼睛吧。",
    "我是不是世界上最可爱的小猫？",
    "喵喵喵？",
    "工作再忙也要记得好好吃饭~",
    "悄悄告诉你：我很喜欢你。",
]


class PetApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)                        # 去掉标题栏
        self.root.attributes("-topmost", True)                  # 始终置顶
        self.root.attributes("-transparentcolor", BG_KEY)       # 色键透明
        self.root.configure(bg=BG_KEY)

        self.canvas = tk.Canvas(
            self.root, width=WINDOW_W, height=WINDOW_H,
            bg=BG_KEY, highlightthickness=0, bd=0,
        )
        self.canvas.pack()
        self.font = tkfont.Font(family="Microsoft YaHei", size=9)

        self.max_x = self.root.winfo_screenwidth() - WINDOW_W
        self.max_y = self.root.winfo_screenheight() - WINDOW_H

        saved_x, saved_y = load_state()
        self.x = self._clamp_x(saved_x) if saved_x is not None else max(self.max_x - 160, 0)
        self.y = self._clamp_y(saved_y) if saved_y is not None else max(self.max_y - 80, 0)
        self._apply_geometry()

        # ---- 动画 / 行为状态 ----
        self.facing = 1
        self.frame = 0
        self.blink = False
        self.mode = "idle"
        self.timer = random.randint(25, 60)
        self.direction = (0, 0)

        # ---- 台词气泡 ----
        self.speech = None
        self._speech_job = None
        self._render_key = None

        # ---- 拖拽状态 ----
        self._dragging = False
        self._drag_moved = False
        self._drag_start = (0, 0, 0, 0, 0.0)

        self._build_menu()
        self._bind_events()
        self._schedule_blink()
        self._loop()

        greeting = "喵～我来啦！" if saved_x is None else "喵～我回来啦。"
        self.root.after(400, lambda: self.speak(greeting))

    # ---------------- 位置 ----------------
    def _clamp_x(self, x):
        return max(0, min(int(x), self.max_x))

    def _clamp_y(self, y):
        return max(0, min(int(y), self.max_y))

    def _apply_geometry(self):
        self.root.geometry(f"{WINDOW_W}x{WINDOW_H}+{self.x}+{self.y}")

    # ---------------- 菜单与事件 ----------------
    def _build_menu(self):
        self.menu = Menu(self.root, tearoff=0)
        self.menu.add_command(label="再说一句", command=self.speak)
        self.menu.add_separator()
        self.menu.add_command(label="退出小猫", command=self.quit)

    def _bind_events(self):
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_motion)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Button-3>", self._on_menu)

    def _on_menu(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def _on_press(self, event):
        self._dragging = True
        self._drag_moved = False
        self._drag_start = (event.x_root, event.y_root, self.x, self.y, time.monotonic())

    def _on_motion(self, event):
        if not self._dragging:
            return
        start_root_x, start_root_y, start_x, start_y, _ = self._drag_start
        dx = event.x_root - start_root_x
        dy = event.y_root - start_root_y
        if abs(dx) > 3 or abs(dy) > 3:
            self._drag_moved = True
        if self._drag_moved:
            self.x = self._clamp_x(start_x + dx)
            self.y = self._clamp_y(start_y + dy)
            self._apply_geometry()

    def _on_release(self, event):
        if not self._dragging:
            return
        self._dragging = False
        if self._drag_moved:
            save_state(self.x, self.y)          # 拖到新位置后立刻记住
        elif time.monotonic() - self._drag_start[4] < 0.35:
            self.speak()                        # 原地轻点 = 说一句台词

    # ---------------- 台词 ----------------
    def speak(self, text=None):
        self.speech = text or random.choice(LINES)
        if self._speech_job:
            self.root.after_cancel(self._speech_job)
        self._speech_job = self.root.after(2800, self._hide_speech)

    def _hide_speech(self):
        self.speech = None
        self._speech_job = None

    def _draw_bubble(self, text):
        left, top, right, bottom = 8, 8, WINDOW_W - 8, 66
        center = WINDOW_W // 2
        self.canvas.create_polygon(
            center - 10, bottom - 1, center + 10, bottom - 1, center, bottom + 14,
            fill="#FFFFFF", outline="#3B2A26", width=2, tags="art",
        )
        self.canvas.create_rectangle(
            left, top, right, bottom,
            fill="#FFFFFF", outline="#3B2A26", width=2, tags="art",
        )
        self.canvas.create_text(
            center, (top + bottom) // 2, text=text, font=self.font,
            fill="#2B2B2B", width=right - left - 18, justify="center", tags="art",
        )

    # ---------------- 动画与走动 ----------------
    def _loop(self):
        if not self._dragging:
            self.timer -= 1
            if self.mode == "walk":
                self._step()
                if self.timer % 3 == 0:
                    self.frame = 1 - self.frame
            if self.timer <= 0:
                self._switch_mode()
        self._render()
        self.root.after(TICK_MS, self._loop)

    def _step(self):
        dx, dy = self.direction
        new_x = self._clamp_x(self.x + dx * SPEED)
        new_y = self._clamp_y(self.y + dy * SPEED)
        if (new_x, new_y) == (self.x, self.y):
            self.direction = (-dx, -dy)             # 碰到屏幕边缘就掉头
            return
        self.x, self.y = new_x, new_y
        self._apply_geometry()
        if dx:
            self.facing = 1 if dx > 0 else -1

    def _switch_mode(self):
        if self.mode == "walk":
            self.mode = "idle"
            self.timer = random.randint(20, 70)
            self.frame = 0
        else:
            self.mode = "walk"
            self.direction = random.choice(DIRECTIONS)
            self.timer = random.randint(16, 50)

    def _render(self):
        key = (self.mode, self.frame, self.facing, self.blink, self.speech)
        if key == self._render_key:
            return
        self._render_key = key
        self.canvas.delete("art")
        bob = -3 if self.mode == "walk" and self.frame == 1 else 0
        sprite.draw_cat(self.canvas, CAT_LEFT, CAT_TOP + bob, SCALE, self.blink, self.facing)
        if self.speech:
            self._draw_bubble(self.speech)

    def _schedule_blink(self):
        self.root.after(random.randint(2500, 6500), self._blink_once)

    def _blink_once(self):
        self.blink = True
        self.root.after(140, self._unblink)

    def _unblink(self):
        self.blink = False
        self._schedule_blink()

    # ---------------- 生命周期 ----------------
    def quit(self):
        save_state(self.x, self.y)
        self.root.destroy()

    def run(self):
        self.root.mainloop()
