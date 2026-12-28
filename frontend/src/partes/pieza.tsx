import { Link, useViewTransitionState } from 'react-router'
import { foto, type Pieza } from '../api'

export function Encaje({ pieza, coche }: { pieza: Pieza; coche?: string }) {
  if (pieza.compatible === true) return <span className="font-semibold text-verde">Le vale a tu {coche ?? 'coche'}</span>
  if (pieza.compatible === false) return <span className="font-semibold text-rojo">No le vale a tu {coche ?? 'coche'}</span>
  return coche ? <span className="text-humo">Hay que confirmar si le vale</span> : null
}

export const existencias = (n: number) => n === 0 ? 'Sin existencias' : n < 4 ? `Quedan ${n}` : `${n} en tienda`

export function Tarjeta({ pieza, coche }: { pieza: Pieza; coche?: string }) {
  const a = `/tienda/${pieza.ref}`, viaja = useViewTransitionState(a)
  return (
    <Link to={a} viewTransition className="sube group grid content-start gap-3 rounded-xl">
      <div className="overflow-hidden rounded-xl bg-chapa transition-colors duration-300 group-hover:bg-senal">
        <img src={foto(pieza.ref)} alt="" width="640" height="640" loading="lazy" decoding="async"
          style={viaja ? { viewTransitionName: 'pieza' } : undefined}
          className={`aspect-square w-full object-contain p-[9%] transition-transform duration-500 ease-salida group-hover:scale-[1.06] ${pieza.stock ? '' : 'opacity-55'}`} />
      </div>
      <div className="grid gap-1">
        <h3 className="font-semibold leading-snug">{pieza.nombre}</h3>
        <p className="flex flex-wrap items-baseline justify-between gap-x-3">
          <span className="rotulo cifras text-xl">{pieza.precio}</span>
          <span className={`text-sm ${pieza.stock ? 'text-humo' : 'font-semibold text-rojo'}`}>{existencias(pieza.stock)}</span>
        </p>
        {pieza.compatible !== true && <p className="text-sm"><Encaje pieza={pieza} coche={coche} /></p>}
      </div>
    </Link>
  )
}

/** Versión en una línea, para el chat. */
export function PiezaEnLinea({ pieza }: { pieza: Pieza }) {
  return (
    <Link to={`/tienda/${pieza.ref}`} viewTransition className="group grid grid-cols-[4.5rem_1fr_auto] items-center gap-3 rounded-xl bg-chapa p-2 pr-4 transition-colors hover:bg-senal">
      <img src={foto(pieza.ref)} alt="" width="640" height="640" className="aspect-square rounded-lg object-contain p-1" />
      <span className="grid min-w-0"><span className="font-semibold leading-snug">{pieza.nombre}</span><span className="text-sm text-humo group-hover:text-tinta">{pieza.ref}, {existencias(pieza.stock).toLowerCase()}</span></span>
      <span className="rotulo cifras">{pieza.precio}</span>
    </Link>
  )
}
