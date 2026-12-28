"""PreToolUse. Para órdenes destructivas y lecturas de secretos antes de que ocurran.

Salir con 2 bloquea la llamada, y lo escrito en stderr le llega al agente como explicación.
Es un cinturón, no una jaula. Una orden rebuscada se lo salta, y para eso están la sandbox y los permisos.
"""

import json
import re
import sys

PELIGRO = [
    (r"\brm\s+(-\w*\s+)*-\w*(rf|fr)\w*|\brm\s+-r\s+-f|\brm\s+-f\s+-r", "Borrado recursivo forzado"),
    (r"Remove-Item\b(?=.*-Recurse)(?=.*-Force)", "Borrado recursivo forzado"),
    (r"git\s+push\b.*(--force(?!-with-lease)|\s-f\b)", "Un push forzado pisa el trabajo de otros"),
    (r"git\s+reset\s+--hard|git\s+clean\s+-\w*f", "Tira cambios sin guardar"),
    (r"--no-verify\b", "Se salta las comprobaciones"),
    (r"\bdrop\s+(table|database|schema)\b|\btruncate\s+table\b", "Borra datos"),
    (r"docker\s+compose\s+.*\bdown\b.*(\s-v\b|--volumes)", "Borra el volumen de la base de datos"),
    (r"(curl|wget|irm|iwr)\b[^|;]*\|\s*(sudo\s+)?(ba|z)?(sh|iex)\b", "Ejecuta algo de internet sin leerlo"),
]
SECRETO = re.compile(r"(^|[\s/\\\"'=])\.env(?!\.example)(\.\w+)?(?=$|[\s\"';|&)])")


def motivo(herramienta: str, entrada: dict) -> str | None:
    if herramienta in ("Bash", "PowerShell"):
        orden = entrada.get("command", "")
        for patron, por_que in PELIGRO:
            if re.search(patron, orden, re.I):
                return por_que
        # Copiar la plantilla a .env sí se puede. Leer el .env, no.
        if SECRETO.search(orden) and not re.match(r"\s*(cp|copy|Copy-Item)\s+\S*\.env\.example\s", orden, re.I):
            return "El .env tiene secretos. Usa .env.example para ver qué variables hay"
    elif SECRETO.search(entrada.get("file_path", "")):
        return "El .env tiene secretos. Usa .env.example para ver qué variables hay"
    return None


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    dato = json.load(sys.stdin)
    if por_que := motivo(dato.get("tool_name", ""), dato.get("tool_input", {})):
        print(f"Bloqueado por .claude/hooks/proteger.py. {por_que}.", file=sys.stderr)
        sys.exit(2)
