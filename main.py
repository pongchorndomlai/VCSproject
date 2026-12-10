import sys
import os
import json
import csv
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QComboBox,
    QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QShortcut, QCheckBox, QFileDialog, QMessageBox
)
from PyQt5.QtCore import QTimer, QElapsedTimer, Qt
from PyQt5.QtGui import QFont, QFontDatabase, QKeySequence

from weather import WeatherWorker, CITIES
from lap_extras import play_beep, format_ms, calculate_lap_stats
from pixel_classroom import PixelClassroom
from portrait_screen import PortraitScreen


class Stopwatch(QWidget):
    def __init__(self):
        super().__init__()
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.record_file = os.path.join(self.base_dir, "record.json")

        # Use QElapsedTimer for drift-free real-time accuracy
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.update_display)
        self.elapsed_timer = QElapsedTimer()
        self.accumulated_ms = 0

        self.last_lap_ms = 0
        self.lap_records = []  # list of (lap_num, total_ms, split_ms)
        self.weather_worker = None
        self.farewell_screen = None

        self.longest_ms, self.longest_str = self.load_record()
        self.digital_font_family = self.load_digital_font()

        self.init_ui()
        self.refresh_weather()
        self.update_button_states()
        self.setup_shortcuts()

    def load_digital_font(self):
        candidates = [
            os.path.join(self.base_dir, "DS-DIGIB.TTF"),
            os.path.join(self.base_dir, "DS-DIGI.TTF"),
            os.path.join(self.base_dir, "fonts", "DS-DIGIB.TTF"),
            os.path.join(self.base_dir, "fonts", "DS-DIGI.TTF"),
        ]
        for path in candidates:
            if os.path.exists(path):
                font_id = QFontDatabase.addApplicationFont(path)
                if font_id != -1:
                    families = QFontDatabase.applicationFontFamilies(font_id)
                    if families:
                        return families[0]
        return "Consolas"

    def init_ui(self):
        self.setWindowTitle("Stopwatch")
        self.setMinimumSize(836, 560)
        self.setStyleSheet("background-color: #f5f7fa;")

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(18, 14, 18, 18)
        main_layout.setSpacing(10)

        # Top bar: Longest record + toggles
        top_bar = QHBoxLayout()
        self.longest_label = QLabel(f"Longest Time: {self.longest_str}")
        self.longest_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.longest_label.setStyleSheet("color: #1e3a5f;")

        self.sound_cb = QCheckBox("Sound")
        self.sound_cb.setChecked(True)
        self.sound_cb.setFont(QFont("Segoe UI", 10))
        self.sound_cb.setFocusPolicy(Qt.NoFocus)

        self.always_on_top_cb = QCheckBox("Always on Top")
        self.always_on_top_cb.setFont(QFont("Segoe UI", 10))
        self.always_on_top_cb.setFocusPolicy(Qt.NoFocus)
        self.always_on_top_cb.stateChanged.connect(self.toggle_always_on_top)

        top_bar.addWidget(self.longest_label)
        top_bar.addStretch()
        top_bar.addWidget(self.sound_cb)
        top_bar.addWidget(self.always_on_top_cb)
        main_layout.addLayout(top_bar)

        # Weather bar
        weather_bar = QHBoxLayout()
        self.city_combo = QComboBox()
        self.city_combo.addItems(list(CITIES.keys()))
        self.city_combo.setFocusPolicy(Qt.NoFocus)
        self.city_combo.setStyleSheet("""
            QComboBox {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                padding: 4px 10px;
                font-size: 11px;
                color: #334155;
            }
        """)
        self.city_combo.currentTextChanged.connect(self.refresh_weather)

        self.weather_btn = QPushButton("Refresh")
        self.weather_btn.setFocusPolicy(Qt.NoFocus)
        self.weather_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                padding: 4px 10px;
                font-size: 11px;
                color: #334155;
            }
            QPushButton:hover { background-color: #e2e8f0; }
        """)
        self.weather_btn.clicked.connect(self.refresh_weather)

        self.weather_label = QLabel("Loading live weather...")
        self.weather_label.setFont(QFont("Segoe UI", 10))
        self.weather_label.setStyleSheet("color: #475569;")

        weather_bar.addWidget(self.city_combo)
        weather_bar.addWidget(self.weather_btn)
        weather_bar.addWidget(self.weather_label)
        weather_bar.addStretch()
        main_layout.addLayout(weather_bar)

        # Digital time display
        self.time_label = QLabel("00:00:00.00")
        self.time_label.setAlignment(Qt.AlignCenter)
        self.time_label.setFont(QFont(self.digital_font_family, 68, QFont.Bold))
        self.time_label.setStyleSheet("""
            QLabel {
                background-color: #bde7ff;
                color: #000000;
                border-radius: 14px;
                padding: 20px 10px;
            }
        """)
        main_layout.addWidget(self.time_label)

        # Main control buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.start_btn = QPushButton("Start")
        self.stop_btn = QPushButton("Stop")
        self.lap_btn = QPushButton("Lap")
        self.reset_btn = QPushButton("Reset")

        btn_style = """
            QPushButton {
                background-color: #e3e5e8;
                color: #111111;
                border: 1px solid #c5c9ce;
                border-radius: 6px;
                padding: 14px 10px;
                font-size: 22px;
                font-weight: bold;
                font-family: "Segoe UI";
            }
            QPushButton:hover { background-color: #d5d9de; }
            QPushButton:pressed { background-color: #c2c7ce; }
            QPushButton:disabled { background-color: #f1f5f9; color: #94a3b8; }
        """

        self.main_buttons = [self.start_btn, self.stop_btn, self.lap_btn, self.reset_btn]
        for btn in self.main_buttons:
            btn.setStyleSheet(btn_style)
            btn.setFocusPolicy(Qt.NoFocus)
            btn_layout.addWidget(btn)

        self.start_btn.clicked.connect(self.start_timer)
        self.stop_btn.clicked.connect(self.stop_timer)
        self.lap_btn.clicked.connect(self.record_lap)
        self.reset_btn.clicked.connect(self.reset_timer)
        main_layout.addLayout(btn_layout)

        # Lap header + Export
        lap_header = QHBoxLayout()
        self.lap_title = QLabel("Lap / Split Times")
        self.lap_title.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.lap_title.setStyleSheet("color: #1e3a5f;")

        self.export_btn = QPushButton("Export Laps (.csv)")
        self.export_btn.setFocusPolicy(Qt.NoFocus)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                padding: 4px 10px;
                font-size: 11px;
                color: #334155;
            }
            QPushButton:hover { background-color: #e2e8f0; }
            QPushButton:disabled { color: #94a3b8; }
        """)
        self.export_btn.clicked.connect(self.export_laps)

        lap_header.addWidget(self.lap_title)
        lap_header.addStretch()
        lap_header.addWidget(self.export_btn)
        main_layout.addLayout(lap_header)

        # Lap stats summary
        self.lap_stats_label = QLabel(calculate_lap_stats([]))
        self.lap_stats_label.setFont(QFont("Consolas", 10))
        self.lap_stats_label.setStyleSheet("color: #475569;")
        main_layout.addWidget(self.lap_stats_label)

        # Lap list + PixelClassroom side by side
        self.lap_list = QListWidget()
        self.lap_list.setFocusPolicy(Qt.NoFocus)
        self.lap_list.setFont(QFont("Consolas", 11))
        self.lap_list.setStyleSheet("""
            QListWidget {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                padding: 6px;
            }
        """)
        self.classroom = PixelClassroom()
        lap_content = QHBoxLayout()
        lap_content.setSpacing(10)
        lap_content.addWidget(self.lap_list, 1)
        lap_content.addWidget(self.classroom, 0, Qt.AlignTop)
        main_layout.addLayout(lap_content, 1)

        # Shortcut hint
        self.hint_label = QLabel("Shortcuts: [Space] Start/Stop  |  [L] Lap  |  [R] Reset")
        self.hint_label.setAlignment(Qt.AlignCenter)
        self.hint_label.setFont(QFont("Segoe UI", 9))
        self.hint_label.setStyleSheet("color: #64748b;")
        main_layout.addWidget(self.hint_label)

        self.setLayout(main_layout)

    def current_total_ms(self) -> int:
        if self.timer.isActive():
            return self.accumulated_ms + self.elapsed_timer.elapsed()
        return self.accumulated_ms

    def update_button_states(self):
        running = self.timer.isActive()
        has_time = self.current_total_ms() > 0 or len(self.lap_records) > 0
        self.start_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)
        self.lap_btn.setEnabled(running)
        self.reset_btn.setEnabled(has_time)
        self.export_btn.setEnabled(len(self.lap_records) > 0)

    def refresh_weather(self):
        if self.weather_worker and self.weather_worker.isRunning():
            return
        city = self.city_combo.currentText()
        self.weather_btn.setEnabled(False)
        self.weather_label.setText(f"Fetching {city} weather...")
        self.weather_worker = WeatherWorker(city)
        self.weather_worker.finished.connect(self.on_weather_ready)
        self.weather_worker.start()

    def on_weather_ready(self, text: str):
        self.weather_label.setText(text)
        self.weather_btn.setEnabled(True)

    def setup_shortcuts(self):
        self.space_shortcut = QShortcut(QKeySequence(Qt.Key_Space), self)
        self.space_shortcut.activated.connect(self.toggle_start_stop)

        self.lap_shortcut = QShortcut(QKeySequence(Qt.Key_L), self)
        self.lap_shortcut.activated.connect(self.record_lap)

        self.reset_shortcut = QShortcut(QKeySequence(Qt.Key_R), self)
        self.reset_shortcut.activated.connect(self.reset_timer)

    def notify_beep(self, freq=1000, duration=200):
        if self.sound_cb.isChecked():
            play_beep(freq, duration)

    def start_timer(self):
        if not self.timer.isActive():
            self.elapsed_timer.start()
            self.timer.start(10)
            self.classroom.set_running(True)
            self.update_button_states()
            self.notify_beep(1000, 450)

    def stop_timer(self):
        if self.timer.isActive():
            self.accumulated_ms += self.elapsed_timer.elapsed()
            self.timer.stop()
            self.classroom.set_running(False)
            self.time_label.setText(format_ms(self.accumulated_ms))
            self.update_button_states()
            self.notify_beep(784, 450)
        self.check_and_save_record()

    def reset_timer(self):
        if self.current_total_ms() == 0 and not self.lap_records:
            return
        if self.timer.isActive():
            self.accumulated_ms += self.elapsed_timer.elapsed()
            self.timer.stop()
        self.classroom.set_running(False)
        self.check_and_save_record()

        self.accumulated_ms = 0
        self.last_lap_ms = 0
        self.lap_records.clear()
        self.time_label.setText("00:00:00.00")
        self.lap_list.clear()
        self.lap_stats_label.setText(calculate_lap_stats([]))
        self.update_button_states()
        self.notify_beep(525, 180)

    def toggle_start_stop(self):
        if self.timer.isActive():
            self.stop_timer()
        else:
            self.start_timer()

    def update_display(self):
        self.time_label.setText(format_ms(self.current_total_ms()))

    def record_lap(self):
        if not self.timer.isActive():
            return
        current_ms = self.current_total_ms()
        lap_num = len(self.lap_records) + 1
        split_ms = current_ms - self.last_lap_ms
        self.last_lap_ms = current_ms
        self.lap_records.append((lap_num, current_ms, split_ms))
        self.classroom.react_to_lap()

        total_str = format_ms(current_ms)
        split_str = format_ms(split_ms)
        item = QListWidgetItem(f"Lap {lap_num:02d}  |  Total: {total_str}  |  +{split_str}")
        self.lap_list.addItem(item)
        self.lap_list.scrollToBottom()

        splits = [r[2] for r in self.lap_records]
        self.lap_stats_label.setText(calculate_lap_stats(splits))
        self.update_button_states()
        self.notify_beep(1175, 200)

    def load_record(self):
        if os.path.exists(self.record_file):
            try:
                with open(self.record_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return int(data.get("longest_ms", 0)), data.get("longest_str", "00:00:00.00")
            except (json.JSONDecodeError, ValueError, OSError):
                pass
        return 0, "00:00:00.00"

    def check_and_save_record(self):
        current_ms = self.current_total_ms()
        if current_ms > self.longest_ms:
            self.longest_ms = current_ms
            self.longest_str = format_ms(current_ms)
            self.longest_label.setText(f"Longest Time: {self.longest_str}")
            try:
                with open(self.record_file, "w", encoding="utf-8") as f:
                    json.dump(
                        {"longest_ms": self.longest_ms, "longest_str": self.longest_str},
                        f,
                        indent=2
                    )
            except OSError as e:
                QMessageBox.warning(self, "Save Error", f"Cannot save record: {e}")

    def toggle_always_on_top(self, state):
        self.setWindowFlag(Qt.WindowStaysOnTopHint, state == Qt.Checked)
        self.show()

    def closeEvent(self, event):
        if self.farewell_screen is None:
            event.ignore()
            self.farewell_screen = PortraitScreen("Goodluck A+", self)
            self.farewell_screen.finished.connect(self.close)
            self.farewell_screen.open()
        elif self.farewell_screen.isVisible():
            event.ignore()
        else:
            super().closeEvent(event)

    def export_laps(self):
        if not self.lap_records:
            QMessageBox.information(self, "Export Laps", "No lap records to export.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Laps", "stopwatch_laps.csv", "CSV Files (*.csv)"
        )
        if path:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["Lap", "Total Time", "Split Time"])
                for lap_num, total_ms, split_ms in self.lap_records:
                    writer.writerow([lap_num, format_ms(total_ms), format_ms(split_ms)])
            QMessageBox.information(self, "Export Laps", "Exported laps successfully.")


def main():
    app = QApplication(sys.argv)
    window = Stopwatch()
    greeting = PortraitScreen("Hello")
    greeting.finished.connect(window.show)
    greeting.open()
    exit_code = app.exec_()
    if window.weather_worker is not None:
        window.weather_worker.wait()
    return exit_code


if __name__ == "__main__":
    sys.exit(main())