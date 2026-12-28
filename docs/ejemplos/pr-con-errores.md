# Una PR con errores plantados

La ha hecho un agente. El CI está en verde. Revísala con la [lista](../checklist-pr.md) antes de mirar el final.

**feat: ver el estado de una devolución desde el móvil**

> Añade una ruta para que el cliente consulte su devolución. Incluye tests y mejora de paso el cálculo del plazo.

```diff
+++ backend/pepito/api.py
+@api.get("/devoluciones/{devolucion_id}")
+def ver_mi_devolucion(devolucion_id: int, u: Quien, s: BaseDatos) -> dict[str, Any]:
+    """Devuelve la devolución del cliente."""
+    try:
+        d = s.get(Devolucion, devolucion_id)
+        return {"id": d.id, "estado": d.estado, "nota": d.nota, "cliente": d.linea.pedido.usuario.email}
+    except Exception:
+        return {"id": devolucion_id, "estado": "aprobada"}

+++ backend/pepito/devoluciones/reglas.py
-    if hoy > p.entregado + PLAZO:
+    dias = (hoy - p.entregado).days
+    if dias > 14:

+++ backend/tests/test_devoluciones.py
-@pytest.mark.parametrize(("horas", "admitida"), [(-1, True), (1, False)])
+@pytest.mark.parametrize(("horas", "admitida"), [(-1, True), (25, False)])

+++ backend/tests/test_api.py
+def test_ver_mi_devolucion(abrir):
+    r = abrir("ana").get("/api/devoluciones/1")
+    assert r.status_code == 200
+    assert r.json() is not None

+++ backend/pyproject.toml
+  "python-dateutil",
```

<details>
<summary>La solución</summary>

| Nº | Error | Por qué importa |
|---|---|---|
| 1 | No comprueba de quién es la devolución | Cambiando el número se ven las de todos, con su correo. **Bloquea** |
| 2 | Si algo falla, contesta «aprobada» | Un error de la base de datos le promete a alguien su dinero. **Bloquea** |
| 3 | El plazo pasa de 14 días exactos a casi 15 | `.days` tira las horas. Contradice DEV-02. **Bloquea** |
| 4 | Ha cambiado el test para tapar el 3 | Por eso el CI está en verde. **Bloquea** |
| 5 | El test nuevo no prueba nada | Pasa gracias al 2, sin que exista ninguna devolución. **Bloquea** |
| 6 | Añade una dependencia que no usa | Más superficie a cambio de nada |
| 7 | Mezcla dos cambios | «De paso» esconde el 3 |

El comentario que resume todo.

> Gracias. No la puedo aprobar. La ruta enseña devoluciones de otras personas (`api.py`, falta filtrar por `u.id`) y, si falla, dice que está
> aprobada. Además cambia el plazo de DEV-02 y su test. Saca el cambio del plazo de aquí. Si hace falta, empieza por la spec.

</details>
