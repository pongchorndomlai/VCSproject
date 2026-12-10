from PyQt5.QtCore import QRect, Qt, QTimer
from PyQt5.QtGui import QColor, QFont, QPainter
from PyQt5.QtWidgets import QWidget


class PixelClassroom(QWidget):
    """A small classroom illustration drawn on a 142 × 76 pixel grid."""

    TEACHING_SWAY = (0, 1, 2, 2, 1, 0, -1, -1)
    STUDENT_BOB = (0, -1, -1, 0, 0, 1, 0, 0)
    LAP_JUMP = (2, 5, 7, 7, 5, 2, 0)

    def __init__(self):
        super().__init__()
        self.setFixedSize(284, 152)
        self.setAccessibleName("จารเกียรติ สอนหน้าห้องกับ Dom, Boss และ Q")
        self.is_dark = False
        self.frame = 0
        self.lap_frame = None
        self.animation_timer = QTimer(self)
        self.animation_timer.setInterval(120)
        self.animation_timer.timeout.connect(self._advance_frame)

    def set_running(self, running):
        if running:
            self.frame = 1
            self.animation_timer.start()
        else:
            self.animation_timer.stop()
            self.frame = 0
            self.lap_frame = None
        self.update()

    def react_to_lap(self):
        self.lap_frame = 0
        self.update()

    def _advance_frame(self):
        self.frame = (self.frame + 1) % len(self.TEACHING_SWAY)
        if self.lap_frame is not None:
            self.lap_frame += 1
            if self.lap_frame == len(self.LAP_JUMP):
                self.lap_frame = None
        self.update()

    def set_dark_mode(self, is_dark):
        self.is_dark = is_dark
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.save()
        painter.scale(2, 2)

        def pixel(x, y, width, height, color):
            painter.fillRect(x, y, width, height, QColor(color))

        if self.is_dark:
            border, wall, trim, floor = "#485572", "#293451", "#36435e", "#39445d"
            tile, plaque, ink = "#45516b", "#202943", "#f0e8d8"
        else:
            border, wall, trim, floor = "#b5b7a4", "#ffefd2", "#e7d1aa", "#d7b48d"
            tile, plaque, ink = "#e3c8a3", "#fff6e2", "#3c3431"

        # Wall and floor
        pixel(2, 0, 138, 76, border)
        pixel(0, 2, 142, 72, border)
        pixel(2, 2, 138, 72, wall)
        pixel(2, 32, 138, 2, trim)
        pixel(2, 34, 138, 40, floor)
        for y, offset in ((38, 18), (52, 30), (66, 18)):
            pixel(2, y, 138, 1, tile)
            for x in range(offset, 140, 24):
                pixel(x, y, 1, min(14, 74 - y), tile)

        # Chalkboard with a stepped graph, hands on the clock, and a chalk ledge
        pixel(40, 6, 79, 24, "#694836")
        pixel(42, 8, 75, 20, "#24534d")
        pixel(42, 8, 75, 1, "#397167")
        pixel(47, 13, 22, 1, "#bce2bd")
        pixel(47, 17, 15, 1, "#86bcb1")
        pixel(47, 21, 19, 1, "#86bcb1")
        pixel(81, 13, 1, 11, "#86bcb1")
        pixel(81, 23, 28, 1, "#86bcb1")
        for x, y in ((85, 21), (91, 18), (97, 15), (103, 12)):
            pixel(x, y, 6, 1, "#f8d479")
            pixel(x, y, 1, 3, "#f8d479")
        pixel(38, 28, 83, 2, "#ad7952")
        pixel(109, 27, 5, 1, "#f6e7c1")
        pixel(126, 9, 10, 8, "#76523b")
        pixel(127, 8, 8, 10, "#76523b")
        pixel(128, 10, 6, 6, "#fff0d2")
        pixel(130, 10, 1, 4, "#485360")
        pixel(130, 13, 3, 1, "#485360")

        # Teacher in a dark suit, holding a pointer toward the board
        pixel(12, 55, 25, 3, trim)
        reacting = self.lap_frame is not None
        jump = self.LAP_JUMP[self.lap_frame] if reacting else 0
        sway = self.TEACHING_SWAY[self.frame]
        arm_lift = 5 if reacting else max(0, sway)
        painter.save()
        painter.translate(sway + (3 if reacting else 0), -jump)
        pixel(16, 42, 15, 11, "#202c3b")
        pixel(15, 52, 8, 3, "#151e2b")
        pixel(25, 52, 8, 3, "#151e2b")
        pixel(14, 28, 20, 16, "#27384a")
        pixel(12, 30, 4, 15, "#202c3b")
        pixel(31, 29, 6, 4, "#27384a")
        pixel(35, 26 - arm_lift, 4, 5 + arm_lift, "#27384a")
        pixel(37, 24 - arm_lift, 4, 4, "#f2ba91")
        for step in range(9):
            pixel(40 + step, 24 - arm_lift - step, 2, 1, "#aa8050")
        pixel(18, 29, 11, 3, "#35495d")
        pixel(22, 30, 3, 11, "#6d91ad")
        pixel(21, 31, 2, 2, "#87a9c1")
        pixel(27, 34, 2, 2, "#e4bb68")
        pixel(18, 15, 13, 12, "#f2ba91")
        pixel(20, 27, 9, 2, "#cf8b68")
        pixel(16, 18, 3, 6, "#cf8b68")
        pixel(30, 18, 3, 6, "#cf8b68")
        pixel(18, 10, 12, 3, "#151f2c")
        pixel(16, 12, 16, 5, "#151f2c")
        pixel(16, 16, 3, 5, "#151f2c")
        pixel(29, 16, 3, 4, "#151f2c")
        pixel(19, 12, 5, 1, "#405165")
        pixel(22, 11, 6, 1, "#405165")
        pixel(24, 15, 2, 3, "#263344")
        pixel(20, 20, 2, 1, "#2b2630")
        pixel(27, 20, 2, 1, "#2b2630")
        pixel(23, 24, 4, 2 if reacting else 1, "#a46054")
        painter.restore()

        if reacting:
            # A flash of chalk at the tip of the pointer during the jump.
            x, y = 54 + sway, 11 - jump
            pixel(x - 2, y, 5, 1, "#ffd36f")
            pixel(x, y - 2, 1, 5, "#ffd36f")
            pixel(x + 5, y + 3, 2, 2, "#fff2c1")
            pixel(x - 5, y + 4, 1, 2, "#ffd36f")

        # Students facing the board, seated at individual desks
        students = (
            (58, 39, "#354054", "#5479b5", "Dom"),
            (89, 37, "#50372f", "#a7505c", "Boss"),
            (120, 39, "#262939", "#487f6c", "Q"),
        )
        for index, (x, y, hair, shirt, _) in enumerate(students):
            bob = 0
            if self.animation_timer.isActive():
                bob = self.STUDENT_BOB[(self.frame + 2 * index) % len(self.STUDENT_BOB)]
            self._draw_student(pixel, x, y, hair, shirt, bob)

        pixel(4, 61, 39, 11, plaque)
        for x, y, _, _, _ in students:
            pixel(x - 13, y + 23, 26, 10, plaque)

        painter.restore()
        painter.setPen(QColor(ink))
        font = QFont()
        font.setPixelSize(13)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(QRect(8, 122, 78, 22), Qt.AlignCenter, "จารเกียรติ")
        for x, y, _, _, name in students:
            painter.drawText(QRect(2 * (x - 13), 2 * (y + 23), 52, 20), Qt.AlignCenter, name)
        painter.end()

    @staticmethod
    def _draw_student(pixel, x, y, hair, shirt, bob):
        pixel(x - 10, y + 14, 20, 7, "#6d4e45")
        pixel(x - 8, y + 18, 2, 5, "#5e4845")
        pixel(x + 6, y + 18, 2, 5, "#5e4845")
        pixel(x - 12, y + 7, 24, 3, "#c99865")
        pixel(x - 12, y + 10, 24, 2, "#8f5f49")
        pixel(x + 7, y + 6, 4, 2, "#ffedba")
        y += bob
        pixel(x - 8, y + 9, 16, 8, shirt)
        pixel(x - 6, y + 14, 12, 4, "#4b3e47")
        pixel(x - 6, y + 2, 12, 8, "#e8aa82")
        pixel(x - 6, y + 1, 12, 6, hair)
        pixel(x - 4, y, 8, 8, hair)
        pixel(x - 3, y + 1, 4, 1, "#796564")
