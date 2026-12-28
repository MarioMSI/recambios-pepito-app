# Despliegue

## En local

```bash
docker compose up --build
```

Abre <http://localhost:8080>. Son tres contenedores. En reposo gastan unos 190 MB de memoria entre todos, medido el 2026-12-28.

- `backend/Dockerfile` instala las dependencias en una capa y copia el código en otra. Cambiar una línea no reinstala nada.
- `frontend/Dockerfile` compila con Node y se queda solo con los archivos y un nginx sin privilegios.
- La API espera a que la base de datos esté lista, y la web a que lo esté la API.

## Dónde ponerlo

Lo mínimo para tenerlo encendido todo el mes, con lo que decía cada página oficial el 2026-12-28. Compruébalo antes de decidir.

| | Servidor propio | Plataforma | Por uso |
|---|---|---|---|
| Ejemplo | Hetzner | Render, Railway o Fly.io | Cloud Run |
| Web y API | Desde 5,49 € sin IVA | Render, 7 $ con 512 MB. Fly.io, 3,69 $ con 512 MB. Railway, 5 $ con 5 $ de uso | Gratis hasta 180.000 vCPU segundo y 2 millones de peticiones |
| PostgreSQL | En el mismo servidor | Render, desde 6 $. Fly.io, desde 4 $ para desarrollo y 38 $ el plan básico | Aparte, y suele costar más que el resto |
| Te ocupas de | Todo. Actualizar, copias y certificado | Casi nada | Casi nada |
| Control | Total | Medio | Poco |
| Cuidado con | Que nadie haga la copia de seguridad | La factura cuando crece | El arranque en frío y que se corten respuestas largas |

El día de la consulta, Hetzner mostraba sus planes pequeños como no disponibles. Mira si hay hueco antes de contar con ello.

**Para el alumnado**, una plataforma. **Para Pepito**, un servidor con Docker Compose, porque enseña lo que las plataformas esconden y
porque se puede mover a cualquier sitio.

## Secretos

| Dónde | Qué hay |
|---|---|
| Repositorio | `.env.example`, sin ningún valor |
| Tu equipo | `.env`, fuera de Git |
| GitHub, por entorno | Cómo entrar al servidor. `SERVIDOR`, `CLAVE_SSH` y `HUELLA_SSH`, y la variable `URL` |
| Servidor | Su propio `.env`, legible solo por su usuario |

Las claves de los modelos no pasan por GitHub. Si una se filtra, se revoca primero y se investiga después.

## Preparar un servidor, una vez

1. Usuario sin privilegios, Docker instalado y solo los puertos 22, 80 y 443 abiertos.
2. `pepito/.env` con `PEPITO_ENTORNO`, `POSTGRES_PASSWORD`, `PEPITO_CLAVE_SESION` e `IMAGENES`.
3. Un proxy delante que ponga HTTPS. Con Caddy son dos líneas.
4. `docker login ghcr.io` con un token que solo lea paquetes.
5. En GitHub, los entornos `staging` y `produccion`. El segundo, con revisores obligatorios.

## El pipeline

`.github/workflows/deploy.yml` lo puede escribir el agente. Esto se mira a mano antes de fusionar.

- Los permisos del token. Lectura por defecto y escritura solo donde haga falta.
- Que producción pide aprobación y que un despliegue no corta a otro a medias.
- Que ningún paso imprime un secreto, tampoco al fallar.
- Que lo que escribe alguien, como el número de versión, se comprueba antes de usarlo en una orden.
- Que al final se mira que contesta la versión nueva, y no solo que la orden terminó.

## Antes de tener clientes de verdad

- [ ] Cambiar la entrada de la demo por un proveedor de identidad ([ADR 0004](adr/0004-sesion.md))
- [ ] Añadir migraciones ([ADR 0002](adr/0002-modelo-de-datos.md))
- [ ] Copia diaria de la base de datos, y haber restaurado una
- [ ] Sacar el límite de mensajes del proceso si hay más de una API
