"""Windows rendering benchmark. Run with the project Python plus psutil."""
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import psutil
from PyQt6.QtCore import QEventLoop, QTimer, Qt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


class Probe(app.PetWidget):
    def paintEvent(self, event):
        super().paintEvent(event)
        paints.append(time.perf_counter())
        if pending and self.is_typing:
            latency.append(paints[-1] - pending.pop())


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def measure(mode):
    pet.state = "SLEEPING" if mode == "sleep" else "IDLE"
    pet.is_typing = False
    pet.typing_timer = 0
    pet.idle_time = 0
    if mode == "preview":
        pet.settings_window.show()
    if mode == "particles":
        pet.settings_window.generator_button.click()
    if mode == "typing":
        keys.start(130)
        load.start(300)
    wait(800)
    paints.clear()
    latency.clear()
    pending.clear()
    ticks = pet.tick_count
    start = time.perf_counter()
    cpu = time.process_time()
    wait(5000)
    cpu = time.process_time() - cpu
    duration = time.perf_counter() - start
    gaps = sorted(b-a for a, b in zip(paints, paints[1:]))
    rss = psutil.Process().memory_info().rss / 2**20
    def p95(samples):
        return sorted(samples)[int(len(samples)*.95)] * 1000 if samples else 0
    print(f"{mode:10} {cpu/duration*100:5.2f} {rss:5.1f} {len(paints)/duration:5.1f} "
          f"{p95(gaps):6.1f} {(pet.tick_count-ticks)/duration:5.1f} {p95(latency):5.1f}", flush=True)
    keys.stop()
    load.stop()
    pet.settings_window.hide()


def strike():
    pending[:] = [time.perf_counter()]
    pet.on_typing_activity()


if __name__ == "__main__":
    qt = app.QApplication([])
    qt.setQuitOnLastWindowClosed(False)
    paints, latency, pending = [], [], []
    with tempfile.TemporaryDirectory() as tmp, patch.object(app.MonitorThread, "start"), \
            patch.object(app.QSystemTrayIcon, "show"), \
            patch.object(app.QCursor, "pos", lambda: app.QPoint(0, 0)):
        app.SETTINGS_FILE = str(Path(tmp) / "settings.json")
        pet = Probe()
        pet.visibility_timer.stop()
        pet.show()
        keys, load = QTimer(), QTimer()
        keys.setTimerType(Qt.TimerType.PreciseTimer)
        keys.timeout.connect(strike)
        load.setTimerType(Qt.TimerType.PreciseTimer)
        load.timeout.connect(lambda: time.sleep(.045))
        print("mode       CPU%   MiB  paint/s p95ms ticks/s key95ms")
        for mode in ("idle", "sleep", "typing", "preview", "particles"):
            measure(mode)
        pet.cleanup()
