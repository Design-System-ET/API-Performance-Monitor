# =========================
# instala dependencias
# =========================
import sys
import subprocess
import threading
import importlib.util
from PyQt6.QtGui import QIcon

def install_requirements_with_ui():
    try:
        with open("requirements.txt") as f:
            packages = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return

    missing = []

    for pkg in packages:
        module_name = pkg.split("==")[0]

        # normalización nombres
        if module_name.lower() == "pyqt6":
            module_name = "PyQt6"

        # remplazo
        if importlib.util.find_spec(module_name) is None:
            missing.append(pkg)

    if missing:
        print("Instalando dependencias faltantes...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", *missing]
        )
        print("Dependencias instaladas. Reiniciá la app.")
        sys.exit(0)

install_requirements_with_ui()


# =========================
# inicia el programa
# =========================
import sys
import time
import asyncio
import aiohttp
import threading
import csv
import json
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel,
    QLineEdit, QSpinBox, QHBoxLayout, QFrame, QGridLayout,
    QFileDialog, QPushButton, QDialog, QTextEdit
)
from PyQt6.QtCore import QTimer, Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


# =========================
# Tarjeta métrica moderna
# =========================
class MetricCard(QFrame):
    def __init__(self, title, color):
        super().__init__()
        self.setMinimumHeight(100)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: #111111;
                border-radius: 16px;
                border: 1px solid #333333;
                padding: 10px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.title = QLabel(title)
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setStyleSheet("""
            font-size: 12px;
            color: #ffffff;
            font-weight: 500;
        """)
        self.value = QLabel("0")
        self.value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.value.setStyleSheet(f"""
            font-size: 20px;
            font-weight: bold;
            color: {color};
        """)
        layout.addWidget(self.title)
        layout.addWidget(self.value)
    def set_value(self, v):
        self.value.setText(str(v))

# =========================
# Diálogo para mostrar respuesta
# =========================
class JsonDialog(QDialog):
    def __init__(self, text):
        super().__init__()
        self.setWindowTitle("JSON Response")
        self.resize(700, 500)
        layout = QVBoxLayout(self)
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setStyleSheet("background-color: #1e1e1e; color: white; font-family: Consolas;")
        self.text_edit.setText(text)
        layout.addWidget(self.text_edit)

# =========================
# Canvas gráfico
# =========================
class MetricsCanvas(FigureCanvas):
    def __init__(self):
        fig = Figure(figsize=(12, 4))
        fig.patch.set_facecolor("#000000")
        self.ax_rps = fig.add_subplot(121)
        self.ax_lat = fig.add_subplot(122)
        super().__init__(fig)
        self.x = []
        self.rps = []
        self.lat = []
        self.ax_rps.set_facecolor("#111111")
        self.ax_lat.set_facecolor("#111111")
    def update_plot(self, t, rps, lat):
        self.x.append(t)
        self.rps.append(rps)
        self.lat.append(lat)
        self.ax_rps.cla()
        self.ax_lat.cla()
        self.ax_rps.set_facecolor("#111111")
        self.ax_lat.set_facecolor("#111111")
        self.ax_rps.plot(self.x, self.rps, color="#00c853")
        self.ax_rps.set_title("RPS", color="#ffffff")
        self.ax_lat.plot(self.x, self.lat, color="#ffab00")
        self.ax_lat.set_title("Latencia ms", color="#ffffff")
        self.ax_rps.tick_params(colors="white")
        self.ax_lat.tick_params(colors="white")
        self.draw()
    def reset(self):
        self.x.clear()
        self.rps.clear()
        self.lat.clear()
        self.ax_rps.cla()
        self.ax_lat.cla()
        self.draw()

# =========================
# Ventana principal
# =========================
class LoadTester(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("API Performance Monitor")
        self.resize(900, 750)
        self.setMinimumWidth(900)
        self.setMinimumHeight(750)
        self.setMaximumWidth(900)
        self.setMaximumHeight(750)
        self.setStyleSheet("background-color: #000000;")
        self.running = False
        self.paused = False
        self.loop = None
        self.req_count = 0
        self.errors = 0
        self.latencies = []
        self.seconds = 0
        self.history = []
        self.stress_mode = False
        self.setWindowIcon(QIcon("Resource/icono.ico"))

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # -------- controles --------
        controls_frame = QFrame()
        controls_frame.setStyleSheet("""
            QFrame { background-color: #222222; border-radius: 8px; }
        """)
        controls_layout = QHBoxLayout(controls_frame)
        controls_layout.setContentsMargins(8, 8, 8, 8)

        self.host_input = QLineEdit("http://localhost:8080")
        self.endpoint_input = QLineEdit("/api/inicio")
        self.users_input = QSpinBox()
        self.users_input.setRange(1, 2000)
        self.users_input.setValue(100)
        self.spawn_input = QSpinBox()
        self.spawn_input.setRange(1, 500)
        self.spawn_input.setValue(50)

        controls_layout.addWidget(QLabel("Host"))
        controls_layout.addWidget(self.host_input)
        controls_layout.addWidget(QLabel("Endpoint"))
        controls_layout.addWidget(self.endpoint_input)
        controls_layout.addWidget(QLabel("Usuarios"))
        controls_layout.addWidget(self.users_input)
        controls_layout.addWidget(QLabel("Spawn"))
        controls_layout.addWidget(self.spawn_input)

        main_layout.addWidget(controls_frame)

        # -------- métricas --------
        cards_layout = QGridLayout()
        self.card_rps = MetricCard("RPS", "#00c853")
        self.card_lat = MetricCard("Latencia ms", "#ffab00")
        self.card_err = MetricCard("Errores", "#ff5252")
        self.card_p95 = MetricCard("p95 ms", "#40c4ff")
        self.card_p99 = MetricCard("p99 ms", "#e040fb")
        cards_layout.addWidget(self.card_rps, 0, 0)
        cards_layout.addWidget(self.card_lat, 0, 1)
        cards_layout.addWidget(self.card_err, 0, 2)
        cards_layout.addWidget(self.card_p95, 1, 0)
        cards_layout.addWidget(self.card_p99, 1, 1)
        main_layout.addLayout(cards_layout)

        # -------- gráfico --------
        self.canvas = MetricsCanvas()
        main_layout.addWidget(self.canvas)
        main_layout.addSpacing(30)

        # -------- botones --------
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        self.start_btn = QPushButton("Iniciar")
        self.pause_btn = QPushButton("Pause")
        self.stop_btn = QPushButton("Detener")
        self.stress_btn = QPushButton("Stress ON/OFF")
        self.view_btn = QPushButton("View Response")
        self.export_btn = QPushButton("Export CSV")

        self.start_btn.setStyleSheet("background-color: #00bfa5; color: white;")
        self.pause_btn.setStyleSheet("background-color: #ffa000; color: white;")
        self.stop_btn.setStyleSheet("background-color: #d32f2f; color: white;")
        self.stress_btn.setStyleSheet("background-color: #ffb300; color: white;")
        self.view_btn.setStyleSheet("background-color: #1976d2; color: white;")
        self.export_btn.setStyleSheet("background-color: #2979ff; color: white;")

        self.stress_led = QFrame()
        self.stress_led.setFixedSize(20, 20)
        self.stress_led.setStyleSheet("""
            QFrame { background-color: #555555; border-radius: 10px; border: 1px solid #333333; }
        """)

        buttons_layout.addWidget(self.start_btn)
        buttons_layout.addWidget(self.pause_btn)
        buttons_layout.addWidget(self.stop_btn)
        buttons_layout.addWidget(self.stress_btn)
        buttons_layout.addWidget(self.stress_led)
        buttons_layout.addWidget(self.view_btn)      # << aquí
        buttons_layout.addWidget(self.export_btn)    # << aquí
        main_layout.addLayout(buttons_layout)

        # conexiones
        self.start_btn.clicked.connect(self.start_test)
        self.pause_btn.clicked.connect(self.toggle_pause)
        self.stop_btn.clicked.connect(self.stop_test)
        self.stress_btn.clicked.connect(self.toggle_stress)
        self.view_btn.clicked.connect(self.view_response_once)  # << callback nuevo
        self.export_btn.clicked.connect(self.export_csv)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_ui)
        self.timer.start(1000)

    # =========================
    def view_response_once(self):
        # Obtiene respuesta una sola vez cuando se presiona
        url = self.host_input.text().strip() + self.endpoint_input.text().strip()

        async def fetch_once(u):
            async with aiohttp.ClientSession() as session:
                try:
                    async with session.get(u) as resp:
                        try:
                            data = await resp.json()
                            text = json.dumps(data, indent=4, ensure_ascii=False)
                        except:
                            text = await resp.text()
                except:
                    text = "<could not fetch response>"
                dlg = JsonDialog(text)
                dlg.exec()

        threading.Thread(target=lambda: asyncio.run(fetch_once(url)), daemon=True).start()

    def start_test(self):
        if self.running:
            return
        self.running = True
        self.paused = False
        self.req_count = 0
        self.errors = 0
        self.latencies.clear()
        self.seconds = 0

        url = self.host_input.text().strip() + self.endpoint_input.text().strip()
        users = self.users_input.value()
        spawn = self.spawn_input.value()

        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        threading.Thread(
            target=lambda: self.loop.run_until_complete(self.run_load(url, users, spawn)),
            daemon=True
        ).start()

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_btn.setText("Resume" if self.paused else "Pause")

    def stop_test(self):
        self.running = False
        self.paused = False
        self.canvas.reset()
        self.history.clear()
        self.pause_btn.setText("Pause")

    def toggle_stress(self):
        self.stress_mode = not self.stress_mode
        if self.stress_mode:
            self.stress_led.setStyleSheet("""
                QFrame { background-color: #00c853; border-radius: 10px; border: 1px solid #333333; }
            """)
        else:
            self.stress_led.setStyleSheet("""
                QFrame { background-color: #555555; border-radius: 10px; border: 1px solid #333333; }
            """)

    def export_csv(self):
        if not self.history:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Guardar CSV", "", "CSV Files (*.csv)")
        if not path:
            return
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["segundo","rps","lat_avg","p95","p99","errores"])
            writer.writerows(self.history)

    def percentile(self, data, p):
        if not data:
            return 0
        data_sorted = sorted(data)
        k = (len(data_sorted)-1)*(p/100)
        f = int(k)
        c = min(f+1, len(data_sorted)-1)
        if f == c:
            return int(data_sorted[int(k)])
        return int(data_sorted[f]*(c-k) + data_sorted[c]*(k-f))

    async def user_loop(self, session, url):
        while self.running:
            if self.paused:
                await asyncio.sleep(0.1)
                continue
            try:
                start = time.time()
                async with session.get(url) as r:
                    latency = (time.time()-start)*1000
                    self.req_count += 1
                    self.latencies.append(latency)
                    if r.status>=400:
                        self.errors += 1
            except:
                self.errors += 1
            await asyncio.sleep(0)

    async def run_load(self, url, users, spawn):
        async with aiohttp.ClientSession() as session:
            tasks = []
            current_users = users
            while self.running:
                if self.stress_mode:
                    current_users += spawn
                while len(tasks)<current_users:
                    tasks.append(asyncio.create_task(self.user_loop(session,url)))
                    await asyncio.sleep(1/max(spawn,1))
                await asyncio.sleep(1)

    def update_ui(self):
        if not self.running or self.paused:
            return
        self.seconds += 1
        rps = self.req_count
        lat_avg = int(sum(self.latencies)/len(self.latencies)) if self.latencies else 0
        err = self.errors
        p95 = self.percentile(self.latencies,95)
        p99 = self.percentile(self.latencies,99)
        self.card_rps.set_value(rps)
        self.card_lat.set_value(lat_avg)
        self.card_err.set_value(err)
        self.card_p95.set_value(p95)
        self.card_p99.set_value(p99)
        self.canvas.update_plot(self.seconds,rps,lat_avg)
        self.history.append([self.seconds,rps,lat_avg,p95,p99,err])
        self.req_count=0
        self.errors=0
        self.latencies.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = LoadTester()
    win.show()
    sys.exit(app.exec())
