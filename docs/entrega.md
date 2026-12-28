# Entrega

Para quien recibe esto y no ha hablado nunca con quien lo hizo.

## El primer día

1. Arráncalo con el [README](../README.md). Si no te funciona en diez minutos, el fallo es del README. Arréglalo.
2. Haz el recorrido completo. Pide una devolución como Ana, apruébala como Pepito y mira la traza en la Sala de máquinas.
3. Lee, por este orden, [AGENTS.md](../AGENTS.md), [arquitectura](arquitectura.md) y [DECISIONS.md](../DECISIONS.md).
4. Coge F12 del [backlog](backlog.md). Es pequeña y te hace pasar por todo.

## Lista de entrega

- [ ] La autoría sigue en `AUTORIA.md`, en el `README.md` y en el pie de la web
- [ ] Arranca desde cero en otro ordenador, siguiendo solo el README
- [ ] `scripts/comprobar.py` pasa
- [ ] Cada variable de entorno está explicada en `.env.example`
- [ ] Quien lo recibe tiene acceso al repositorio, al servidor, al dominio y al proveedor del modelo
- [ ] Las claves de quien se va están revocadas
- [ ] Hay copia de la base de datos y se ha restaurado una
- [ ] Los fallos conocidos están escritos

## Lo que está a medias, sin adornos

- Se entra eligiendo una persona. Antes de abrirlo hay que poner identidad de verdad ([ADR 0004](adr/0004-sesion.md)).
- No hay migraciones ([ADR 0002](adr/0002-modelo-de-datos.md)).
- El límite de mensajes vive en la memoria de un proceso. Con dos API, cada una lleva su cuenta.
- El aviso del mostrador solo se ve en la web. El correo es F12.
- Las conversaciones se guardan para siempre ([ficha](gobernanza/ficha.md)).
