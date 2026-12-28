---
name: alta-pieza
description: Da de alta una pieza nueva en el catálogo de Pepito, con validación y comprobación de que el buscador la encuentra. Úsala cuando pidan añadir, dar de alta o meter una referencia nueva.
argument-hint: [datos del proveedor]
---

# Alta de una pieza

Es el comando `/ficha` convertido en skill. El comando escribía un JSON y confiaba en que estuviera bien.
Aquí un script lo comprueba, así que la parte que tiene que salir siempre igual ya no depende del modelo.

1. Escribe la ficha en un archivo temporal con esta forma.

```json
{
  "ref": "BT-560", "nombre": "Batería Varta EFB 65 Ah", "categoria": "Baterías",
  "texto": "Qué es y el síntoma que lleva a comprarla.",
  "hechos": {"precio": "129,00 €", "stock": "4 uds", "garantia": "3 años", "compatible": "Seat León 2013-2020"}
}
```

2. Compruébala sin guardar nada.

```bash
uv run --project backend python .claude/skills/alta-pieza/scripts/alta.py ficha.json --busca "no arranca por las mañanas"
```

3. Si sale bien, enseña el resultado y pide permiso. Con el sí, repite la orden con `--guardar`.
4. Avisa de que falta la foto, `frontend/public/piezas/<REF>.webp`, y de que hay que reiniciar la demo para verla.

No corrijas el script para que acepte una ficha. Si rechaza un dato, pregunta por él.
