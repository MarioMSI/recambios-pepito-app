# Contar una decisión técnica a quien no es técnico

## Como sale sola

> Hemos implementado un human-in-the-loop con interrupts de LangGraph y persistencia en Postgres para mitigar el riesgo de excessive agency.

## Como se entiende

> **El asistente no devuelve dinero. Lo prepara y decide Pepito.**
>
> Alguien puede engañar a una IA para que diga que sí a todo. Por eso el botón de aprobar no lo tiene ella. Le cuesta a Pepito unos segundos
> por devolución y nos quita el riesgo de pagar algo que no toca.
>
> Si dentro de tres meses casi todas se aprueban sin cambios, hablamos de aprobar solas las de menos de 20 €.
>
> **Necesitamos** que alguien mire el mostrador dos veces al día. ¿Quién puede?

## Por qué funciona

1. La conclusión va primero. Si solo leen una frase, que sea esa.
2. Habla de dinero, tiempo y riesgo, y no de cómo está hecho.
3. Dice lo que cuesta. Si solo cuentas lo bueno, no te creen.
4. Termina con una petición concreta.

## Informe de avance

```bash
uv run --project backend python scripts/informe_avance.py --desde "1 week ago"
```

Los datos salen de los commits y del backlog. Después se le pide al agente.

> Con estos datos, escribe el avance para dirección en menos de 150 palabras. Qué se puede hacer hoy que la semana pasada no, qué va con retraso
> y qué necesitamos. Sin nombres de herramientas. Si algo no está en los datos, no lo pongas.

Lo que preocupa lo escribe una persona. No está en los commits.
