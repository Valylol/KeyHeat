"""US ANSI tenkeyless layout, in Windows virtual-key codes and key units."""

def letters(chars):
    return [(ord(c), c, 1) for c in chars]


def key(code, name, size=1):
    return (code, name, size)


def gap(size):
    return (None, "", size)


ROWS = [
    [key(27, "Esc"), gap(1)]
    + [key(111+i, f"F{i}") if i else gap(.5)
       for i in [1,2,3,4,0,5,6,7,8,0,9,10,11,12]]
    + [gap(.35), key(44, "PrtSc"), key(145, "ScrLk"), key(19, "Pause")],
    [key(192, "`")] + letters("1234567890") + [
        key(189, "-"), key(187, "="), key(8, "Backspace", 2),
        gap(.35), key(45, "Ins"), key(36, "Home"), key(33, "PgUp")],
    [key(9, "Tab", 1.5)] + letters("QWERTYUIOP") + [
        key(219, "["), key(221, "]"), key(220, "\\", 1.5),
        gap(.35), key(46, "Del"), key(35, "End"), key(34, "PgDn")],
    [key(20, "Caps", 1.75)] + letters("ASDFGHJKL") + [
        key(186, ";"), key(222, "'"), key(13, "Enter", 2.25)],
    [key(160, "Shift", 2.25)] + letters("ZXCVBNM") + [
        key(188, ","), key(190, "."), key(191, "/"),
        key(161, "Shift", 2.75), gap(1.35), key(38, "↑")],
    [key(code, name, 6.25 if code == 32 else 1.25)
     for code, name in [(162, "Ctrl"), (91, "Win"), (164, "Alt"), (32, "Space"),
                        (165, "Alt"), (92, "Win"), (93, "Menu"), (163, "Ctrl")]]
    + [gap(.35), key(37, "←"), key(40, "↓"), key(39, "→")],
]
NAMES = {code: name for row in ROWS for code, name, _ in row if code}
NAMES.update({code: side + " " + NAMES[code] for code, side in
              [(160,"L"),(161,"R"),(162,"L"),(163,"R"),(164,"L"),(165,"R"),(91,"L"),(92,"R")]})


class Counts:
    def __init__(self):
        self.values = dict.fromkeys(NAMES, 0)
        self.down = set()

    def update(self, code, pressed):
        if code not in self.values:
            return False
        if not pressed:
            self.down.discard(code)
            return False
        if code in self.down:
            return False
        self.down.add(code)
        self.values[code] += 1
        return True

    def stats(self):
        used = [k for k, count in self.values.items() if count]
        most = max(used, key=self.values.get, default=None)
        least = min(used, key=self.values.get, default=None)
        return sum(self.values.values()), most, least
