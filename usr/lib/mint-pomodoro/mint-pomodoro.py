#!/usr/bin/python3
import os
import gi

from datetime import datetime
import locale

gi.require_version("Gtk", "3.0")
gi.require_version("XApp", "1.0")
gi.require_version("Notify", "0.7")

from gi.repository import Gtk, GLib, XApp, Notify
from timer_engine import PomodoroEngine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOCAL_UI = os.path.normpath(os.path.join(BASE_DIR, "../../share/mint-pomodoro/mint-pomodoro.ui"))
SYSTEM_UI = "/usr/share/mint-pomodoro/mint-pomodoro.ui"
UI_FILE = LOCAL_UI if os.path.exists(LOCAL_UI) else SYSTEM_UI


class MintPomodoroApp:
    def __init__(self):
        Notify.init("Mint Pomodoro")
        self.engine = PomodoroEngine()
        self.timeout_id = None

        self.builder = Gtk.Builder()
        self.builder.add_from_file(UI_FILE)

        self.window = self.builder.get_object("main_window")
        self.status_label = self.builder.get_object("status_label")


        try:
            locale.setlocale(locale.LC_TIME, "pt_BR.UTF-8")
        except locale.Error:
            pass

        self.datetime_label = self.builder.get_object("datetime_label")
        GLib.timeout_add_seconds(30, self.on_clock_tick)



        self.timer_label = self.builder.get_object("timer_label")
        self.start_btn = self.builder.get_object("start_button")
        self.pause_btn = self.builder.get_object("pause_button")
        self.reset_btn = self.builder.get_object("reset_button")
        self.about_item = self.builder.get_object("about_menu_item")

        self.window.connect("destroy", self.on_quit) # type: ignore
        self.start_btn.connect("clicked", self.on_start) # type: ignore
        self.pause_btn.connect("clicked", self.on_pause) # type: ignore
        self.reset_btn.connect("clicked", self.on_reset) # type: ignore
        self.about_item.connect("activate", self.on_about) # type: ignore

        self.update_ui()
        self.window.show_all() # type: ignore

    def on_start(self, _widget):
        if not self.engine.running:
            self.engine.running = True
            self.timeout_id = GLib.timeout_add_seconds(1, self.on_tick)
            self.start_btn.set_sensitive(False) # type: ignore
            self.pause_btn.set_sensitive(True) # type: ignore

    def on_pause(self, _widget):
        self.engine.running = False
        if self.timeout_id:
            GLib.source_remove(self.timeout_id)
            self.timeout_id = None
        self.start_btn.set_sensitive(True) # type: ignore
        self.pause_btn.set_sensitive(False) # type: ignore

    def on_reset(self, _widget):
        self.on_pause(None)
        self.engine.reset()
        self.update_ui()

    def on_about(self, _widget):
        about_dialog = Gtk.AboutDialog(transient_for=self.window, modal=True) # type: ignore
        about_dialog.set_program_name("Mint Pomodoro")
        about_dialog.set_version("1.0.0")
        about_dialog.set_comments("Temporizador Pomodoro nativo para Linux Mint")
        about_dialog.set_website("https://github.com/everaldobass")
        about_dialog.set_website_label("Página web")
        about_dialog.set_authors(["Everaldo do Nascimento"])
        about_dialog.set_logo_icon_name("appointment-soon")
        about_dialog.set_license_type(Gtk.License.GPL_3_0)
        about_dialog.run() # type: ignore
        about_dialog.destroy()

    def on_tick(self):
        finished = self.engine.tick()
        self.update_ui()

        if finished:
            msg = (
                "Hora de descansar (5 min)!"
                if not self.engine.is_work_session
                else "De volta ao foco (25 min)!"
            )
            notification = Notify.Notification.new("Mint Pomodoro", msg, "appointment-soon")
            notification.show()

        return self.engine.running


    def on_clock_tick(self):
        self.update_datetime()
        return True

    def update_datetime(self):
        now = datetime.now()
        formatted = now.strftime("%H:%M - %a, %d de %B de %Y").capitalize()
        self.datetime_label.set_text(formatted) # type: ignore


    def update_ui(self):
        self.timer_label.set_text(self.engine.format_time()) # type: ignore
        mode_text = "Sessão de Foco" if self.engine.is_work_session else "Pausa Curta"
        self.status_label.set_text(mode_text) # type: ignore
        self.update_datetime()




    def on_quit(self, _widget):
        Notify.uninit()
        Gtk.main_quit() # type: ignore

    


if __name__ == "__main__":
    app = MintPomodoroApp()
    Gtk.main() # type: ignore