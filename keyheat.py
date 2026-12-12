import sys
from math import sqrt
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap, QIcon
from PySide6.QtWidgets import QApplication, QWidget, QCheckBox, QMessageBox
from model import Counts, NAMES, ROWS
import keyboard_input

BG = "#101016"
WHITE = "#f6f5ff"
MUTED = "#abaaba"
RAMP = ["#292934", "#493984", "#7751d9", "#bd51bf", "#ff6879", "#ffae58"]


def heat(value):
    t = sqrt(value) * (len(RAMP)-1)
    i = min(int(t), len(RAMP)-2)
    a, b = [QColor(c).getRgb()[:3] for c in RAMP[i:i+2]]
    return QColor(*(round(x+(y-x)*(t-i)) for x, y in zip(a, b)))


def logo():
    pix = QPixmap(64, 64)
    pix.fill(Qt.transparent)
    with QPainter(pix) as p:
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        for i, h in enumerate([24, 46, 34, 56]):
            p.setBrush(QColor(RAMP[i+2]))
            p.drawRoundedRect(2+i*16, (64-h)/2, 12, h, 6, 6)
    return pix


class KeyHeat(QWidget):
    def __init__(self):
        super().__init__()
        self.counts = Counts()
        self.mark = logo()
        self.setWindowIcon(QIcon(self.mark))
        self.setWindowTitle("KeyHeat")
        self.setMinimumSize(820, 490)
        self.resize(1060, 620)
        self.background = QCheckBox("Count in other apps", self)
        self.background.setFocusPolicy(Qt.NoFocus)
        self.background.setStyleSheet("""
            QCheckBox {color: #cfcedb; font: 14px 'Segoe UI'; spacing: 9px}
            QCheckBox::indicator {width: 16px; height: 16px; border-radius: 5px;
                background: #23232d; border: 1px solid #676579}
            QCheckBox::indicator:checked {background: #ac87ff; border: 3px double #302747}
        """)
        self.background.adjustSize()
        self.background.toggled.connect(self.configure)

    def configure(self, enabled=False):
        self.counts.down.clear()
        try:
            keyboard_input.register(int(self.winId()), enabled)
        except OSError as error:
            QMessageBox.critical(self, "Keyboard unavailable", str(error))
            self.close()
        self.update()

    def nativeEvent(self, kind, message):
        if (kind == b"windows_generic_MSG" and hasattr(self, "background")
                and (self.isActiveWindow() or self.background.isChecked())
                and keyboard_input.process(message, self.counts)):
            self.update()
        return False, 0

    def changeEvent(self, event):
        if event.type() == event.Type.ActivationChange and hasattr(self, "background"):
            if not self.background.isChecked():
                self.counts.down.clear()
            self.update()
        super().changeEvent(event)

    def resizeEvent(self, event):
        self.background.move(self.width()-self.background.width()-32, 29)

    def paintEvent(self, event):
        with QPainter(self) as p:
            p.fillRect(self.rect(), QColor(BG))
            p.setRenderHint(QPainter.Antialiasing)
            scale = min(self.width()/1060, self.height()/620)
            p.translate((self.width()-1060*scale)/2, (self.height()-620*scale)/2)
            p.scale(scale, scale)
            left = Qt.AlignLeft | Qt.AlignVCenter

            def label(x, y, w, h, text, size, color=WHITE, align=left, bold=False):
                font = QFont("Segoe UI")
                font.setPixelSize(size)
                font.setWeight(QFont.DemiBold if bold else QFont.Normal)
                p.setFont(font)
                p.setPen(QColor(color))
                p.drawText(QRectF(x,y,w,h), align, text)

            def box(x,y,w,h,color,r=8,edge=None):
                p.setPen(QPen(QColor(edge), 1) if edge else Qt.NoPen)
                p.setBrush(QColor(color))
                p.drawRoundedRect(QRectF(x,y,w,h), r, r)

            p.drawPixmap(32, 22, 36, 36, self.mark)
            label(80, 14, 150, 50, "KeyHeat", 27, bold=True)
            active = self.isActiveWindow() or self.background.isChecked()
            box(218, 37, 8, 8, "#61e1b5" if active else MUTED, 4)
            label(234, 25, 100, 30, "Live" if active else "Paused", 14, MUTED)
            total, most, least = self.counts.stats()
            counts = self.counts.values
            peak = counts.get(most, 1)
            for i, (title, key, color) in enumerate([
                ("Total keypresses", None, "#c2aaff"),
                ("Most used", most, "#ffae58"),
                ("Least used", least, "#a89bff")
            ]):
                x = 32 + i*337
                box(x, 84, 322, 108, "#1c1c26", 15, "#30303d")
                label(x+20, 96, 260, 26, title, 16, MUTED)
                value = NAMES.get(key, "—") if i else f"{total:,}"
                label(x+19, 122, 282, 56, value, 35 if len(value)<8 else 27,
                      color if i else WHITE, bold=True)
                if key:
                    n = counts[key]
                    label(x+19, 136, 282, 35, f"{n:,}×", 17, MUTED,
                          Qt.AlignRight | Qt.AlignVCenter)

            label(34, 212, 260, 36, "Keyboard activity", 19, bold=True)
            label(770, 212, 60, 36, "Less", 14, MUTED)
            for i in range(10):
                box(810+i*17, 223, 14, 14, heat((i/9)**2), 4)
            label(990, 212, 50, 36, "More", 14, MUTED)
            for j, row in enumerate(ROWS):
                x = 32
                y = 266 + 54*j + (10 if j else 0)
                for code, name, units in row:
                    width = units*1002/18.35
                    if code:
                        fraction = counts[code]/peak
                        box(x, y, width-6, 48, heat(fraction), 8,
                            "#3b3b48" if not fraction else None)
                        label(x, y, width-6, 48, name, 13 if len(name)>3 else 16,
                              "#211323" if fraction>.58 else WHITE, Qt.AlignCenter, True)
                    x += width


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = KeyHeat()
    window.show()
    window.configure()
    if window.isVisible():
        sys.exit(app.exec())
