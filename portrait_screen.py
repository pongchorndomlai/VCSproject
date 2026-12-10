from pathlib import Path

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtWidgets import QDialog, QLabel, QVBoxLayout


class PortraitScreen(QDialog):
    DURATION_MS = 2000

    def __init__(self, message, parent=None):
        super().__init__(parent, Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_QuitOnClose, False)
        self.setWindowTitle(message)
        self.setStyleSheet("QDialog { background: #172a40; }")

        portrait = QLabel()
        portrait.setAccessibleName("จารเกียรติ")
        portrait.setAlignment(Qt.AlignCenter)
        portrait.setFixedSize(288, 360)
        image_path = Path(__file__).with_name("teacher_portrait.png")
        image = QPixmap(str(image_path))
        portrait.setPixmap(image.scaled(
            portrait.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))

        caption = QLabel(message)
        caption.setAlignment(Qt.AlignCenter)
        caption.setFont(QFont("Segoe UI", 22, QFont.Bold))
        caption.setFixedHeight(68)
        caption.setStyleSheet(
            "background: #172a40; color: #fff1bc; border-top: 3px solid #53c7f7;"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(portrait)
        layout.addWidget(caption)
        self.setFixedSize(layout.sizeHint())

        self.dismiss_timer = QTimer(self)
        self.dismiss_timer.setSingleShot(True)
        self.dismiss_timer.setTimerType(Qt.PreciseTimer)
        self.dismiss_timer.setInterval(self.DURATION_MS)
        self.dismiss_timer.timeout.connect(self.accept)

    def showEvent(self, event):
        super().showEvent(event)
        self.dismiss_timer.start()

    def reject(self):
        # Keep the message visible for its full duration.
        pass
