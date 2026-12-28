import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router'

const PASOS = [
  ['Ana lo cuenta en el chat', 'Quiere devolver unas pastillas. El asistente busca el pedido, comprueba las condiciones y prepara la solicitud.'],
  ['Ana dice que sí', 'Antes de enviar nada se le enseña qué va a pasar. Si dice que no, no se guarda ni una línea.'],
  ['Pepito lo aprueba', 'La solicitud llega al mostrador y la resuelve una persona. El asistente no tiene ningún botón para devolver dinero.'],
] as const

/** El papel de una devolución, que se rellena según avanza el texto. */
export function Recorrido() {
  const [hecho, setHecho] = useState(0)
  const lista = useRef<HTMLOListElement>(null)
  useEffect(() => {
    const o = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) setHecho(Number((e.target as HTMLElement).dataset.n)) }, { rootMargin: matchMedia('(min-width:768px)').matches ? '-45% 0px -45% 0px' : '-68% 0px -22% 0px' })
    lista.current?.querySelectorAll('[data-n]').forEach(x => o.observe(x))
    return () => o.disconnect()
  }, [])
  return (
    <section className="oscuro bg-tinta text-white">
      <div className="pagina grid gap-x-16 md:grid-cols-[1fr_minmax(0,33rem)]">
        <h2 className="rotulo pt-20 text-[clamp(1.9rem,4.4vw,4.2rem)] md:col-span-2 md:max-w-[18ch] md:pt-32">El asistente prepara. Una persona decide.</h2>
        <div className="sticky top-16 z-10 -mx-2 self-start bg-tinta pb-3 pt-6 md:order-2 md:top-28 md:mx-0 md:pb-28 md:pt-16"><Papel hecho={hecho} /></div>
        <ol ref={lista} className="md:order-1">
          {PASOS.map(([t, d], i) => (
            <li key={t} data-n={i} className={`grid min-h-[56svh] content-center gap-3 transition-opacity duration-300 md:min-h-[72svh] ${hecho === i ? '' : 'opacity-45'}`}>
              <h3 className="rotulo text-2xl md:text-5xl">{t}</h3>
              <p className="max-w-[44ch] text-lg text-[#c9cdd3] md:text-xl">{d}</p>
              {i === 2 && <Link to="/pregunta" state={{ mensaje: 'Quiero devolver las pastillas PF-102' }} viewTransition className="boton boton-senal mt-3 justify-self-start">Probar la devolución</Link>}
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}

function Papel({ hecho }: { hecho: number }) {
  const fila = (t: string, v: string, listo: boolean) => (
    <div className="flex justify-between gap-4 border-b border-dashed border-black/30 py-2 md:py-3">
      <dt className="text-humo">{t}</dt><dd className={`text-right font-semibold transition-opacity duration-500 ${listo ? '' : 'opacity-0'}`}>{v}</dd>
    </div>
  )
  return (
    <div className="relative rounded-sm bg-white p-5 text-tinta md:p-7" aria-hidden="true"
      style={{ clipPath: 'polygon(0 0,100% 0,100% calc(100% - 10px),97.5% 100%,95% calc(100% - 10px),92.5% 100%,90% calc(100% - 10px),87.5% 100%,85% calc(100% - 10px),82.5% 100%,80% calc(100% - 10px),77.5% 100%,75% calc(100% - 10px),72.5% 100%,70% calc(100% - 10px),67.5% 100%,65% calc(100% - 10px),62.5% 100%,60% calc(100% - 10px),57.5% 100%,55% calc(100% - 10px),52.5% 100%,50% calc(100% - 10px),47.5% 100%,45% calc(100% - 10px),42.5% 100%,40% calc(100% - 10px),37.5% 100%,35% calc(100% - 10px),32.5% 100%,30% calc(100% - 10px),27.5% 100%,25% calc(100% - 10px),22.5% 100%,20% calc(100% - 10px),17.5% 100%,15% calc(100% - 10px),12.5% 100%,10% calc(100% - 10px),7.5% 100%,5% calc(100% - 10px),2.5% 100%,0 calc(100% - 10px))' }}>
      <div className="mb-2 flex items-center justify-between md:mb-4">
        <span className="rotulo text-xl md:text-2xl">Devolución</span>
        <img src="/piezas/PF-102.webp" alt="" width="640" height="640" className="size-14 rounded bg-chapa object-contain p-1 md:size-20" />
      </div>
      <dl className="pb-3 text-[0.95rem] md:pb-5 md:text-base">
        {fila('Pieza', 'Pastillas PF-102', true)}{fila('Pedido', 'PP-1001, hace 3 días', true)}{fila('Sin montar y con caja', 'Comprobado', true)}
        {fila('Clienta', 'Ana lo confirma', hecho > 0)}{fila('Mostrador', 'Pepito lo aprueba', hecho > 1)}
      </dl>
      {hecho > 1 && <span className="sella rotulo absolute right-4 top-6 rotate-12 rounded border-4 border-rojo bg-white/85 px-3 py-1 text-lg text-rojo md:top-8 md:text-2xl">APROBADA</span>}
    </div>
  )
}
