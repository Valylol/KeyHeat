import sys
from math import sqrt
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap, QIcon, QFontMetricsF
from PySide6.QtWidgets import QApplication, QWidget, QCheckBox, QMessageBox
from model import Counts, NAMES, ROWS
import keyboard_input

BG = "#191a1c"
WHITE = "#f4f3ef"
MUTED = "#b9bab9"
RAMP = ["#343638", "#60432a", "#98501e", "#d37922", "#ffac37", "#ffda80"]


def heat(value):
    t = sqrt(value) * (len(RAMP) - 1)
    i = min(int(t), len(RAMP) - 2)
    a, b = [QColor(c).getRgb()[:3] for c in RAMP[i:i+2]]
    return QColor(*(round(x + (y - x) * (t - i)) for x, y in zip(a, b)))


def ink(color):
    def linear(channel):
        return ((channel + .055) / 1.055) ** 2.4 if channel > .04045 else channel / 12.92

    luminance = sum(linear(v) * weight for v, weight in
                    zip(color.getRgbF(), (.2126, .7152, .0722)))
    return "#080808" if luminance > .185 else "#ffffff"


def box(p, rect, color, radius=4, edge=None):
    p.setPen(QPen(QColor(edge), 1) if edge else Qt.NoPen)
    p.setBrush(QColor(color))
    p.drawRoundedRect(rect, radius, radius)


def label(p, rect, text, size, color=WHITE, centered=False, mono=False, bold=False):
    font = QFont("Consolas" if mono else "Segoe UI")
    font.setWeight(QFont.DemiBold if bold else QFont.Normal)
    font.setPixelSize(size)
    while QFontMetricsF(font).horizontalAdvance(text) > rect.width() and font.pixelSize() > 11:
        font.setPixelSize(font.pixelSize() - 1)
    p.setFont(font)
    p.setPen(QColor(color))
    p.drawText(rect, Qt.AlignCenter if centered else Qt.AlignLeft | Qt.AlignVCenter, text)


def cap(p, rect, name, fraction, down=False):
    face = heat(fraction)
    box(p, rect, face.darker(165), 6)
    top = rect.adjusted(1, 3 if down else 0, -1, -4 if not down else -1)
    box(p, top, face, 5, face.lighter(123))
    size = 14 if len(name) > 1 else 18
    label(p, top.adjusted(2, 0, -2, 0), name, size,
          ink(face) if fraction else "#dedfdd", centered=True, bold=True)
    if name in ("F", "J"):
        box(p, QRectF(top.center().x()-6, top.bottom()-6, 12, 2), face.lighter(145), 1)


def logo():
    pix = QPixmap(64, 64)
    pix.fill(Qt.transparent)
    with QPainter(pix) as p:
        p.setRenderHint(QPainter.Antialiasing)
        box(p, QRectF(2, 4, 60, 56), "#ad651e", 12)
        box(p, QRectF(3, 3, 58, 48), "#ffba52", 10)
        label(p, QRectF(0, 0, 64, 50), "K", 36, BG, centered=True, bold=True)
    return pix


class KeyHeat(QWidget):
    def __init__(self):
        super().__init__()
        self.counts = Counts()
        self.mark = logo()
        self.setWindowIcon(QIcon(self.mark))
        self.setWindowTitle("KeyHeat")

        self.setMinimumSize(840, 460)
        self.resize(1080, 568)
        self.setFocusPolicy(Qt.StrongFocus)
        self.background = QCheckBox("Count in other apps", self)
        # Keep ordinary Space presses from enabling background input on launch.
        self.background.setFocusPolicy(Qt.NoFocus)
        self.background.setToolTip("Press F6 to focus this control, then Space to toggle it")
        self.background.setStyleSheet("""
            QCheckBox {color: #cacac7; font: 14px 'Segoe UI'; spacing: 8px;
                       padding: 4px; border: 1px solid transparent; border-radius: 4px}
            QCheckBox:hover {color: white; background: #303133}
            QCheckBox:focus {border-color: #ffba52}
            QCheckBox::indicator {width: 16px; height: 16px; border-radius: 4px;
                background: #232426; border: 1px solid #878887}
            QCheckBox::indicator:checked {background: #ffba52; border: 3px double #272727}
        """)
        self.setFocus()
        self.background.adjustSize()
        self.background.toggled.connect(self.configure)

    def configure(self, enabled=False):
        self.counts.down.clear()
        self.setFocus()
        try:
            keyboard_input.register(int(self.winId()), enabled)
        except OSError as error:
            QMessageBox.critical(self, "Keyboard unavailable", str(error))
            self.close()
        self.update()

    def nativeEvent(self, kind, message):
        if (kind == b"windows_generic_MSG" and hasattr(self, "background")
                and (self.isActiveWindow() or self.background.isChecked())
                and self.process_key(message)):
            self.update()
        return False, 0

    def changeEvent(self, event):
        if event.type() == event.Type.ActivationChange and hasattr(self, "background"):
            if not self.background.isChecked():
                self.counts.down.clear()
            self.update()
        super().changeEvent(event)

    def keyPressEvent(self, event):
        # Tab and Space are common gaming inputs. Require explicit focus first.
        if event.key() == Qt.Key_F6 and not event.isAutoRepeat():
            if self.background.hasFocus():
                self.setFocus()
            else:
                self.background.setFocus()
        else:
            super().keyPressEvent(event)

    def process_key(self, message):
        held = len(self.counts.down)
        changed = keyboard_input.process(message, self.counts)
        return changed or held != len(self.counts.down)

    def resizeEvent(self, event):
        self.background.move(self.width() - self.background.width() - 28,
                             32 - self.background.height() // 2)

    def paintEvent(self, event):
        with QPainter(self) as p:
            p.fillRect(self.rect(), QColor(BG))
            p.setRenderHint(QPainter.Antialiasing)
            p.drawPixmap(32, 16, 32, 32, self.mark)
            label(p, QRectF(76, 12, 100, 40), "KeyHeat", 22, bold=True)
            active = self.isActiveWindow() or self.background.isChecked()
            box(p, QRectF(188, 28, 8, 8), "#ffba52" if active else MUTED)
            label(p, QRectF(204, 12, 120, 40), "Live" if active else "Paused", 14, MUTED)
            box(p, QRectF(32, 64, self.width()-64, 1), "#333436", 0)

            total, most, least = self.counts.stats()
            counts = self.counts.values
            peak = counts.get(most, 1)
            width = self.width() - 64
            section = width * .32
            label(p, QRectF(32, 80, section, 24), "Total keypresses", 14, MUTED)
            label(p, QRectF(30, 104, section-32, 44), f"{total:,}", 36, mono=True)
            for i, (title, code) in enumerate([("Most used", most), ("Least used", least)]):
                x = 32 + round(width * (.36 + .34*i))
                box(p, QRectF(x-32, 88, 1, 56), "#37383a", 0)
                label(p, QRectF(x, 80, 160, 24), title, 14, MUTED)
                if code:
                    name = NAMES[code]
                    size = max(40, len(name)*9 + 20)
                    cap(p, QRectF(x, 108, size, 36), name, counts[code]/peak)
                    label(p, QRectF(x+size+12, 104, width*.30-size-12, 40),
                          f"{counts[code]:,}×", 24, mono=True)
                else:
                    label(p, QRectF(x, 104, 80, 40), "—", 24, MUTED)

            y = 172
            label(p, QRectF(32, y, 220, 24), "Keyboard activity", 16, bold=True)
            x = self.width() - 32
            label(p, QRectF(x-216, y, 44, 24), "Less", 14, MUTED)
            for i in range(8):
                box(p, QRectF(x-172+i*16, y+6, 12, 12), heat((i/7)**2), 2)
            label(p, QRectF(x-36, y, 40, 24), "More", 14, MUTED)
            box(p, QRectF(20, 208, width+24, self.height()-228), "#101113", 12, "#303133")
            pitch = (width + 4) / 18.35
            row_height = (self.height() - 256) / 6
            for j, row in enumerate(ROWS):
                offset = 0
                y = 220 + j*row_height + (12 if j else 0)
                for code, name, units in row:
                    if code:
                        rect = QRectF(32+offset*pitch, y, units*pitch-4, row_height-4)
                        cap(p, rect, name, counts[code]/peak, code in self.counts.down)
                    offset += units


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = KeyHeat()
    window.show()
    window.configure()
    if window.isVisible():
        sys.exit(app.exec())
