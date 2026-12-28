import { Link } from 'react-router'

const BLOQUES = [
  ['Preparar', ['Harness', 'Problema', 'Plan', 'Costes', 'Skills y hooks']],
  ['Especificar', ['MCP y multiagente', 'Documentar', 'Spec', 'Implementar', 'Arquitectura']],
  ['Construir', ['Construir y depurar', 'Testing', 'Equipo', 'Integración continua', 'Versiones']],
  ['Producción', ['Despliegue', 'Seguridad del código', 'Seguridad del agente', 'Observabilidad', 'Cierre']],
] as const

export function Temario() {
  return (
    <section className="bg-chapa py-20 md:py-32">
      <div className="pagina grid gap-12 md:gap-16">
        <div className="grid gap-5 md:grid-cols-[1.3fr_1fr] md:items-end md:gap-16">
          <h2 className="rotulo text-[clamp(1.9rem,4.4vw,4.2rem)]">Esta tienda también se desmonta</h2>
          <p className="max-w-[48ch] text-lg text-humo">Es el proyecto del Intensive Master. Está terminada desde el primer día y en cada sesión se quita una pieza para volver a construirla en directo.</p>
        </div>
        <ol className="grid gap-x-8 gap-y-10 sm:grid-cols-2 lg:grid-cols-4">
          {BLOQUES.map(([nombre, sesiones], b) => (
            <li key={nombre} className="sube">
              <h3 className="rotulo border-b-2 border-tinta pb-3 text-xl">{nombre}</h3>
              <ol start={b * 5 + 1}>
                {sesiones.map((s, i) => <li key={s} className="flex gap-4 border-b border-black/15 py-2.5"><span className="cifras w-5 text-right font-semibold">{b * 5 + i + 1}</span>{s}</li>)}
              </ol>
            </li>
          ))}
        </ol>
        <Link to="/maquinas" viewTransition className="boton justify-self-start">Ver la tienda por dentro</Link>
      </div>
    </section>
  )
}
