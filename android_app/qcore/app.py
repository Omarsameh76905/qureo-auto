# -*- coding: utf-8 -*-
"""
=============================================================================
         QUREO AUTO SOLVER 2026 - ANDROID MOBILE APP (KIVY / PYDROID3 / APK)
=============================================================================
"""

import time
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.progressbar import ProgressBar
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle

from . import solver_engine

Window.clearcolor = (0.07, 0.09, 0.13, 1)



class StyledCard(BoxLayout):
    def __init__(self, bg_color=(0.12, 0.15, 0.21, 1), **kwargs):
        super().__init__(**kwargs)
        self.bg_color = bg_color
        with self.canvas.before:
            Color(*self.bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[16])
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


class QureoMobileApp(App):
    def build(self):
        self.title = "Qureo Auto Solver 2026"
        self.is_running = False

        root = BoxLayout(orientation="vertical", padding=18, spacing=14)

        # Header
        header = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            height=95,
            padding=14,
            bg_color=(0.11, 0.22, 0.38, 1)
        )
        header.add_widget(Label(
            text="[b]QUREO AUTO SOLVER 2026[/b]",
            markup=True,
            font_size="21sp",
            color=(0.38, 0.85, 1, 1)
        ))
        header.add_widget(Label(
            text="Direct API Engine • Arabic & English • 42 Chapters",
            font_size="12sp",
            color=(0.82, 0.88, 0.95, 1)
        ))
        root.add_widget(header)

        # Credentials Form Card
        form = StyledCard(orientation="vertical", size_hint_y=None, height=275, padding=16, spacing=10)

        form.add_widget(Label(
            text="Student Code (User ID):",
            size_hint_y=None,
            height=22,
            halign="left",
            text_size=(Window.width - 68, None),
            color=(0.85, 0.9, 0.96, 1)
        ))
        self.user_input = TextInput(
            hint_text="e.g. 123456789",
            multiline=False,
            size_hint_y=None,
            height=44,
            background_color=(0.17, 0.21, 0.29, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.38, 0.85, 1, 1),
            padding=[12, 10]
        )
        form.add_widget(self.user_input)

        form.add_widget(Label(
            text="Password:",
            size_hint_y=None,
            height=22,
            halign="left",
            text_size=(Window.width - 68, None),
            color=(0.85, 0.9, 0.96, 1)
        ))
        self.pass_input = TextInput(
            hint_text="Enter student password",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=44,
            background_color=(0.17, 0.21, 0.29, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.38, 0.85, 1, 1),
            padding=[12, 10]
        )
        form.add_widget(self.pass_input)

        # Chapter range row
        ch_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=44, spacing=10)
        self.start_ch_input = TextInput(
            text="1",
            hint_text="Start Ch",
            input_filter="int",
            multiline=False,
            background_color=(0.17, 0.21, 0.29, 1),
            foreground_color=(1, 1, 1, 1),
            padding=[12, 10]
        )
        self.end_ch_input = TextInput(
            text="42",
            hint_text="End Ch",
            input_filter="int",
            multiline=False,
            background_color=(0.17, 0.21, 0.29, 1),
            foreground_color=(1, 1, 1, 1),
            padding=[12, 10]
        )
        ch_row.add_widget(self.start_ch_input)
        ch_row.add_widget(self.end_ch_input)
        form.add_widget(ch_row)

        root.add_widget(form)

        # Action Buttons
        btn_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=52, spacing=10)
        self.solve_btn = Button(
            text="START AUTO SOLVE",
            bold=True,
            font_size="15sp",
            background_normal="",
            background_color=(0.12, 0.65, 0.45, 1)
        )
        self.solve_btn.bind(on_press=self.on_start_solve)
        btn_row.add_widget(self.solve_btn)

        self.bot_btn = Button(
            text="RUN TG BOT",
            bold=True,
            font_size="13sp",
            size_hint_x=0.42,
            background_normal="",
            background_color=(0.18, 0.45, 0.78, 1)
        )
        self.bot_btn.bind(on_press=self.on_start_tg_bot)
        btn_row.add_widget(self.bot_btn)
        root.add_widget(btn_row)

        # Progress Bar
        self.progress = ProgressBar(max=100, value=0, size_hint_y=None, height=16)
        root.add_widget(self.progress)

        # Live Console Output
        log_card = StyledCard(orientation="vertical", padding=12)
        scroll = ScrollView()
        self.log_label = Label(
            text="Ready. Enter Student ID & Password, then tap START AUTO SOLVE.",
            size_hint_y=None,
            halign="left",
            valign="top",
            font_size="13sp",
            color=(0.88, 0.93, 0.98, 1)
        )
        self.log_label.bind(
            width=lambda *x: setattr(self.log_label, "text_size", (self.log_label.width, None)),
            texture_size=lambda *x: setattr(self.log_label, "height", self.log_label.texture_size[1])
        )
        scroll.add_widget(self.log_label)
        log_card.add_widget(scroll)
        root.add_widget(log_card)

        return root

    def append_log(self, msg):
        def _update(dt):
            self.log_label.text = f"{msg}\n" + "-" * 34 + f"\n{self.log_label.text}"
        Clock.schedule_once(_update, 0)

    def on_start_tg_bot(self, instance):
        instance.disabled = True
        instance.text = "BOT RUNNING"
        self.append_log("Starting background Telegram Bot...")
        def _run_bot():
            try:
                from . import telegram_bot
                telegram_bot.start_polling()
            except Exception as e:
                self.append_log(f"Bot Error: {e}")
        threading.Thread(target=_run_bot, daemon=True).start()

    def on_start_solve(self, instance):
        if self.is_running:
            return

        student_id = self.user_input.text.strip()
        password = self.pass_input.text.strip()
        if not student_id or not password:
            self.append_log("ERROR: Please enter both Student Code and Password.")
            return

        try:
            start_ch = max(1, min(42, int(self.start_ch_input.text or 1)))
            end_ch = max(1, min(42, int(self.end_ch_input.text or 42)))
        except ValueError:
            start_ch, end_ch = 1, 42

        if start_ch > end_ch:
            start_ch, end_ch = end_ch, start_ch

        self.is_running = True
        self.solve_btn.disabled = True
        self.solve_btn.text = "SOLVING..."
        self.progress.value = 5
        self.append_log(f"Connecting for account {student_id} (Ch {start_ch}..{end_ch})...")

        def _worker():
            t0 = time.time()
            try:
                def on_prog(txt):
                    self.append_log(txt)
                    Clock.schedule_once(lambda dt: setattr(self.progress, "value", min(95, self.progress.value + 7)), 0)

                res = solver_engine.run_solver(
                    user=student_id,
                    pwd=password,
                    start_ch=start_ch,
                    end_ch=end_ch,
                    callback=on_prog
                )
                elapsed = time.time() - t0

                if res.get("success"):
                    d_tot = res["total_diamonds"]
                    d_max = res["max_diamonds"]
                    lang_name = res["language"]
                    Clock.schedule_once(lambda dt: setattr(self.progress, "value", 100), 0)
                    self.append_log(
                        f"DONE! Account {student_id} solved in {elapsed:.1f}s!\n"
                        f"Diamonds: {d_tot}/{d_max} | Course: {lang_name}"
                    )
                else:
                    Clock.schedule_once(lambda dt: setattr(self.progress, "value", 0), 0)
                    self.append_log(f"FAILED: {res.get('error', 'Unknown error')}")
            except Exception as e:
                self.append_log(f"EXCEPTION: {e}")
            finally:
                def _reset(dt):
                    self.is_running = False
                    self.solve_btn.disabled = False
                    self.solve_btn.text = "START AUTO SOLVE"
                Clock.schedule_once(_reset, 0)

        threading.Thread(target=_worker, daemon=True).start()


def launch():
    QureoMobileApp().run()
