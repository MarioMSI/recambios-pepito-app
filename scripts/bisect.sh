#!/usr/bin/env bash
# Busca el commit que rompió el plazo de devolución. Se lanza dentro del repositorio de práctica.
#   uv run --project <ruta a backend> bash bisect.sh
set -euo pipefail

# La prueba vive fuera del repositorio, porque bisect cambia de commit y se la llevaría por delante.
prueba="$(mktemp -d)/prueba.py"
cat > "$prueba" <<'PY'
import sys
from datetime import datetime, timedelta

sys.path.insert(0, ".")
from pepito.devoluciones.reglas import Peticion, valorar
from pepito.modelos import EstadoPedido

entregado = datetime(2026, 12, 1, 12, 0)
p = Peticion(EstadoPedido.ENTREGADO, entregado, electrica=False, montada=False, embalaje_original=True)
# Una hora antes de cumplirse los 14 días todavía se puede.
sys.exit(0 if valorar(p, entregado + timedelta(days=14, hours=-1)).admitida else 1)
PY

git bisect start main funcionaba
git bisect run python -B "$prueba"
git --no-pager show --stat --format='%nEl culpable%n%h  %s' refs/bisect/bad
git bisect reset
