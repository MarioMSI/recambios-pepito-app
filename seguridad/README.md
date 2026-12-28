# Laboratorio de seguridad

Código con fallos a propósito para la sesión 17. No forma parte de Pepito, no se importa desde la aplicación, no se
despliega y ningún contenedor lo incluye.

| Fallo | OWASP 2025 | Qué se consigue |
|---|---|---|
| La búsqueda pega el texto en el SQL | A05 Injection | Leer los correos de los clientes desde el buscador |
| El pedido no comprueba de quién es | A01 Broken Access Control | Ver el pedido de otra persona cambiando un número |
| La clave está en el código | A02 Security Misconfiguration | Firmar una cookie de empleado |
| Las unidades no se validan | A06 Insecure Design | Pedir -5 unidades y que la tienda te deba dinero |
| Una dependencia antigua | A03 Software Supply Chain Failures | Usar un fallo ya publicado |
| Si falla la comprobación, deja pasar | A10 Mishandling of Exceptional Conditions | Entrar mandando una cookie rota |

- `laboratorio/` es lo que se audita. `corregido/` es la solución y no se enseña hasta el final.
- `probar.py` lanza cada ataque contra las dos versiones. En una entran todos y en la otra ninguno.

```bash
uv run --project backend python seguridad/probar.py
```

## En clase

1. Trabaja en una rama sin `corregido/`. La etiqueta `s17-inicio` está por crear.
2. Pide la auditoría con la skill `auditoria` apuntando a `seguridad/laboratorio/`.
3. Compara lo que encuentra con la tabla. Las herramientas solo ven dos, la inyección (`S608` de ruff) y la dependencia
   (pip-audit). La clave se les escapa porque la variable tiene nombre en español y ningún patrón la reconoce.
   Autorización, diseño y errores solo los ve quien lee, persona o agente.
4. Arregla uno a uno y lanza `probar.py` después de cada cambio.
5. Mete la comprobación en `.github/workflows/seguridad.yml` y rompe algo para verla en rojo.
