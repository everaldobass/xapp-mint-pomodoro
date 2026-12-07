#!/usr/bin/python3

class PomodoroEngine:
    WORK_SECONDS = 25 * 60
    BREAK_SECONDS = 5 * 60

    def __init__(self):
        self.is_work_session = True
        self.remaining_seconds = self.WORK_SECONDS
        self.running = False

    def tick(self):
        """Reduz 1 segundo. Retorna True se o ciclo atual terminou."""
        if not self.running:
            return False

        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            return False

        self.switch_mode()
        return True

    def switch_mode(self):
        """Alterna entre Foco e Pausa."""
        self.is_work_session = not self.is_work_session
        self.remaining_seconds = (
            self.WORK_SECONDS if self.is_work_session else self.BREAK_SECONDS
        )

    def reset(self):
        """Restaura o tempo inicial do modo atual."""
        self.running = False
        self.remaining_seconds = (
            self.WORK_SECONDS if self.is_work_session else self.BREAK_SECONDS
        )

    def format_time(self):
        minutes, seconds = divmod(self.remaining_seconds, 60)
        return f"{minutes:02d}:{seconds:02d}"