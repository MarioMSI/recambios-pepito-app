"""Notification. Suena cuando el agente necesita algo, para no estar mirando la pantalla."""

import shutil
import subprocess
import sys

if __name__ == "__main__":
    sys.stdin.read()
    if sys.platform == "win32":
        import winsound

        winsound.MessageBeep()
    elif sys.platform == "darwin":
        subprocess.run(["osascript", "-e", 'display notification "Te necesito" with title "Pepito"'], check=False)
    elif shutil.which("notify-send"):
        subprocess.run(["notify-send", "Pepito", "Te necesito"], check=False)
