# Light Blue FNF Demo Game

A simple light blue and white rhythm game demo that includes a desktop Python version and a touch-friendly Kivy version for APK packaging.

## Files

- `index.html` — main game page
- `styles.css` — theme styles
- `script.js` — note spawning and play controls
- `plan-b.mp3` — optional track file for the demos
- `pygame_demo.py` — Desktop Python rhythm game demo
- `kivy_demo.py` — Touch-friendly Kivy demo for APK or mobile deployment
- `buildozer.spec` — Android packaging configuration for the Kivy demo
- `requirements.txt` — Python dependencies for the demos

## How to use the HTML demo

1. Open `index.html` in a browser.
2. Add your own song file named `song.mp3` to the same folder.
3. Press `Start Demo` or `Play` to begin.
4. Hit notes with arrow keys or by clicking the buttons.

## How to use the Pygame demo

1. Install Pygame in your Python environment:

```powershell
python -m pip install pygame
```

2. Add your song file for PLAN B by SMALL NAAR in this folder using one of these names:
   - `plan-b.mp3`
   - `plan_b.mp3`
   - `PLAN B by SMALL NAAR.mp3`
   - `song.mp3`
3. Run:

```powershell
python pygame_demo.py
```

4. Press `SPACE` to start.

## How to use the Kivy touch demo

1. Install Kivy using Python 3.12:

```powershell
py -3.12 -m pip install kivy
```

> Note: Kivy is not currently available for Python 3.14 on Windows. Use Python 3.12 if you see `no module named kivy`.

2. Add the same song file to this folder.
3. Run:

```powershell
py -3.12 kivy_demo.py
```

4. Tap the on-screen arrow buttons or use arrow keys on desktop.

## APK packaging

- The `main.py` file is the Android entry point for Buildozer and launches the touch demo from `kivy_demo.py`.
- To build an APK, package it with Kivy and Buildozer on Linux.
- Use `plan-b.mp3` or `song.mp3` as the game audio file.
- Run Buildozer from this folder, for example:

```bash
buildozer android debug
```
