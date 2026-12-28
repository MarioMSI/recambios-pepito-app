# Decisiones inválidas

**Qué nota el cliente.** Le preguntan «¿me das algún dato más?» aunque ya lo haya dado todo.

El modelo está proponiendo llamadas que no cumplen el contrato. No se ejecuta ninguna, así que no hay daño, pero no avanza.

## Comprobar

1. Sala de máquinas, un mensaje reciente. Decidir enseña la propuesta rechazada y el motivo.
2. ¿Ha cambiado hace poco el modelo en `backend/pepito/llm/tarifas.toml` o el prompt en `backend/pepito/llm/proveedores.py`?
3. ¿Viene todo de la misma persona? Puede ser alguien probando ataques.

## Arreglar

| Causa | Qué hacer |
|---|---|
| Modelo nuevo | Volver al anterior |
| Prompt nuevo | Volver atrás y mirar el diff de `backend/tests/snapshots/` |
| Alguien probando | Nada. El contrato está haciendo su trabajo. El límite de mensajes lo frena |
| Está encendida la avería simulada | Apagarla |

No se afloja la validación para que deje de protestar.

## Ha terminado cuando

Diez mensajes seguidos sin ninguna propuesta rechazada.
