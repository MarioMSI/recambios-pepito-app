# Costes

Dos preguntas distintas. Cuánto cuesta construirlo y cuánto cuesta tenerlo encendido.
Precios comprobados el 2026-12-28. Cambian, así que lo que hay que aprender es la fórmula.

## La fórmula

```text
coste = (entrada sin caché × precio de entrada + entrada con caché × precio de caché + salida × precio de salida) / 1.000.000
```

Los precios están en `backend/pepito/llm/tarifas.toml` y el cálculo en `backend/pepito/llm/router.py`. Para probar otro precio,
se cambia el archivo y ya está.

| Modelo | Entrada | Entrada con caché | Salida | Lo usamos para |
|---|---|---|---|---|
| gpt-6-luna | 0,10 | 0,01 | 0,50 | Decidir el siguiente paso |
| gpt-6.2-sol | 2,00 | 0,10 | 10,00 | Escribir la respuesta y leer fotos |
| claude-haiku-5-5 | 0,10 | 0,01 | 0,50 | Decidir el siguiente paso |
| claude-sonnet-5-6 | 2,00 | 0,10 | 10,00 | Escribir la respuesta y leer fotos |

Dólares por millón de tokens, tarifa estándar. Fuentes, las páginas oficiales de precios de OpenAI y de Anthropic.

## Lo que cuesta una consulta

Una consulta con búsqueda son dos decisiones y una respuesta. Es una **estimación**, con tamaños redondeados.

| Paso | Entrada | Salida | Con el reparto actual | Todo con el modelo potente |
|---|---|---|---|---|
| Decidir, dos veces | 2 × 1.200 | 2 × 80 | 0,00032 $ | 0,00640 $ |
| Redactar | 1.500 | 120 | 0,00420 $ | 0,00420 $ |
| **Total** | | | **0,0045 $** | **0,0106 $** |

Repartir modelos deja el coste en menos de la mitad y el cliente no lo nota, porque lo que lee lo sigue escribiendo el bueno.
Con mil consultas al mes son 4,50 $ frente a 10,60 $.

El real se mira en la Sala de máquinas, por mensaje y en total. El modo aula cuesta cero porque no llama a nadie.

### Los tres frenos

1. `PEPITO_COSTE_MAXIMO_TURNO_USD` corta un turno que se dispara.
2. Cuatro pasos como mucho por turno, en `backend/pepito/agente/permisos.py`.
3. Veinte mensajes por minuto y persona, en `backend/pepito/seguridad/sesion.py`.

## Lo que cuesta construirlo

| Cómo se paga | Compensa cuando |
|---|---|
| Suscripción | Trabajas con el agente casi a diario. Pagas lo mismo uses lo que uses, con un límite de uso |
| API | Lo usas a ratos, lo metes en un CI o necesitas saber el coste exacto de cada tarea |

El punto de equilibrio es una división. Precio de la suscripción entre lo que te cuesta una sesión por API. Si una sesión sale por
2 $ y la suscripción cuesta 20 $, a partir de diez sesiones al mes gana la suscripción. Mide la tuya con el gasto que enseña
tu herramienta al cerrar.

## Presupuesto mensual

Para mil consultas al mes, en un servidor pequeño. Rellena la última columna con lo que pagues de verdad.

| Concepto | Estimado | Real |
|---|---|---|
| Modelo, 1.000 consultas | 4,50 $ | |
| Servidor o plataforma | 7 a 20 $ | |
| Base de datos gestionada, si no va en el mismo servidor | 0 a 38 $ | |
| Dominio | 1 $ | |
| Sentry, plan gratuito | 0 $ | |
| Revisión del agente en 20 PR, con tope de 1 $ | 20 $ como mucho | |
| **Total** | **33 a 84 $** | |

Lo que más pesa no es el modelo de la tienda, sino el agente que revisa. Por eso lleva tope. Precios de alojamiento, en
[despliegue](despliegue.md).
