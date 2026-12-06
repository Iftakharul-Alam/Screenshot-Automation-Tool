# Screenshot Automation Tool

A user-controlled desktop screenshot application written in Python with Tkinter, PyAutoGUI and Pillow.

## Install

Requires Python 3.10+ and a graphical desktop session.

```bash
python -m pip install -r requirements.txt
python screenshot_automation_tool.py
```

On Linux, your desktop may require additional system packages for screenshot support; Wayland may restrict screen capture. On macOS, grant Screen Recording permissions to the terminal or Python application. On Windows, use a normal interactive desktop session.

## Usage

1. Choose the output folder and PNG or JPEG format.
2. Choose Full screen or configure a custom region in primary-screen pixel coordinates.
3. Optionally set a delay and timestamp overlay.
4. Click **Capture Once** or **Start Automatic Capture**.
5. Click **Stop Automatic Capture** to stop recurring screenshots.
6. Select an image from the gallery to preview it; export the session log as CSV.

## Privacy and safety

Screenshots can contain sensitive information. Captures are saved locally, are never uploaded, and only occur after explicit user action. Automatic capture stops when the app closes. The app does not hide itself, bypass OS permissions, or record keystrokes.

## Notes

- The interval begins after the preceding capture completes, so actual spacing can be slightly longer.
- Capture settings should be chosen before starting; stop and restart to change scheduling.
- The app uses the primary display for custom-region coordinates.
- No always-on background service or system-tray scheduling is included.
- Filename timestamps include microseconds to avoid collisions.
- CSV logs cover the current application session only.

## GitHub

Repository: `screenshot-automation-tool-python`

Topics: python, tkinter, pyautogui, pillow, screenshots, automation, desktop-app

MIT License.
