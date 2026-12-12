# KeyHeat

A live keyboard heatmap for Windows, built with Python and PySide6. See which keys you lean on during a game or a coding session.

![KeyHeat with sample gaming counts](preview.png)

## Use it

Open KeyHeat and press a few keys. Purple keys have fewer presses and orange keys have the most. Colors scale to your busiest key.

- **Total keypresses** counts presses on the 87 displayed keys. Holding a key counts once.
- **Most used** and **least used** compare keys with at least one press. Ties go to the first key in keyboard order, starting at Esc. Both cards can show the same key.
- **Count in other apps** is off by default. Turn it on to count while gaming, typing elsewhere or using another window. With it on, even presses in sensitive fields can affect the counts. Switch it off before typing anything private.

KeyHeat uses Windows Raw Input. It keeps counters and the set of currently held keys in memory. It does not collect text, save a sequence of presses, write statistics to disk or send them anywhere. Close the window to clear the session.

The keyboard uses US ANSI tenkeyless labels. Other layouts can differ, and the number pad and media buttons are outside the map. Some Windows shortcuts may switch focus.

## Run from source

Tested with Python 3.12 on 64-bit Windows. In PowerShell, from this folder, run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python keyheat.py
```

## Test and build

```powershell
.\.venv\Scripts\python -m unittest -v
.\.venv\Scripts\python -m pip install pyinstaller==6.22.3
.\.venv\Scripts\python -m PyInstaller --onefile --windowed --name KeyHeat --icon keyheat.ico keyheat.py
```

The executable appears in `dist`. The app uses `model.py` for layout and counters, `keyboard_input.py` for Windows input, and `keyheat.py` for the interface.
