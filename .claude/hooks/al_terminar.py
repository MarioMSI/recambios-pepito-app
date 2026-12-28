"""Stop. No deja cerrar el turno con la documentación apuntando a algo que ya no existe."""

import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if json.load(sys.stdin).get("stop_hook_active"):
        sys.exit(0)  # Ya se le ha avisado una vez. Insistir sería un bucle.
    r = subprocess.run(
        [sys.executable, str(RAIZ / "scripts" / "comprobar_docs.py")], capture_output=True, encoding="utf-8"
    )
    if r.returncode:
        print(f"La documentación no cuadra con el código.\n{r.stdout}{r.stderr}", file=sys.stderr)
        sys.exit(2)
