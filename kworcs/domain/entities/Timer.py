class Timer:
    def __init__(self, control_panel_widget, label_widget, on_expire=None):
        self.control_panel_widget = control_panel_widget
        self.label_widget = label_widget
        self._seconds_count = 0
        self._timer_job = None
        self._paused = False
        self._initial_seconds = None
        self.on_expire = on_expire

    def start(self, seconds: int):
        if self._timer_job:
            self.control_panel_widget.after_cancel(self._timer_job)
            self._timer_job = None
        self._initial_seconds = seconds
        self._seconds_count = seconds
        self._paused = False  # only clear when explicitly starting a new countdown
        self._schedule_tick()

    def pause(self):
        if self._timer_job:
            self.control_panel_widget.after_cancel(self._timer_job)
            self._timer_job = None
        self._paused = True

    def resume(self):
        # Always clear _paused and schedule tick regardless of previous state
        if self._seconds_count > 0:
            self._paused = False
            if self._timer_job is None:
                self._schedule_tick()

    def stop(self):
        if self._timer_job:
            self.control_panel_widget.after_cancel(self._timer_job)
            self._timer_job = None
        self._seconds_count = 0
        self._paused = False
        self._update_display()

    def _schedule_tick(self):
        self._update_display()
        self._seconds_count += 1
        self._timer_job = self.control_panel_widget.after(1000, self._schedule_tick)

    def _update_display(self):
        hours = self._seconds_count // 3600
        minutes = (self._seconds_count // 60) % 60
        seconds = self._seconds_count % 60
        if hours > 0:
            self.label_widget.config(text=f"{hours:02}:{minutes:02}:{seconds:02}")
        else:
            self.label_widget.config(text=f"{minutes:02}:{seconds:02}")
