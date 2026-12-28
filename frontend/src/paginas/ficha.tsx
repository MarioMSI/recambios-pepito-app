import { Link, useParams } from 'react-router'
import { foto, type Ficha } from '../api'
import { useDatos } from '../datos'
import { Encaje, existencias, Tarjeta } from '../partes/pieza'
import { useSesion } from '../sesion'
import { SelectorCoche } from './tienda'

const NOMBRES: Record<string, string> = { compatible: 'Para', garantia: 'Garantía', start_stop: 'Start-Stop', homologada: 'Homologación' }

export function PaginaFicha() {
  const { ref = '' } = useParams(), { coche } = useSesion()
  const { datos: p, fallo } = useDatos<Ficha>(`/piezas/${ref}?coche=${encodeURIComponent(coche)}`)
  const modelo = coche.split(' ').slice(0, 2).join(' ')
  return (
    <div className="pb-24">
      <div className="pagina grid gap-8 pt-6 md:grid-cols-2 md:gap-14 md:pt-10">
        <div className="self-start rounded-2xl bg-senal md:sticky md:top-24">
          <img src={foto(ref)} alt={p?.nombre ?? ''} width="640" height="640" style={{ viewTransitionName: 'pieza' }} className="mx-auto aspect-square w-full max-w-[min(100%,72svh)] object-contain p-[9%]" />
        </div>
        {fallo && <div className="grid content-center justify-items-start gap-4"><h1 className="rotulo text-3xl">{fallo}</h1><Link className="boton" to="/tienda">Volver a la tienda</Link></div>}
        {p && (
          <div className="grid content-start gap-7 md:py-6">
            <div className="grid gap-3">
              <Link to="/tienda" viewTransition className="justify-self-start font-medium underline underline-offset-4">{p.categoria}</Link>
              <h1 className="rotulo text-[clamp(1.75rem,3.4vw,3rem)]">{p.nombre}</h1>
              <p className="text-humo">{p.ref}</p>
            </div>
            <div className="flex flex-wrap items-baseline gap-x-5 gap-y-1"><span className="rotulo cifras text-4xl md:text-5xl">{p.precio}</span><span className={p.stock ? 'text-humo' : 'font-semibold text-rojo'}>{existencias(p.stock)}</span></div>
            <p className="max-w-[56ch] text-lg">{p.descripcion}</p>
            <div className="grid gap-3 rounded-xl bg-chapa p-5">
              <SelectorCoche />
              <p className="text-lg" role="status">{coche ? <Encaje pieza={p} coche={modelo} /> : <span className="text-humo">Dime tu coche y te digo si le vale.</span>}</p>
            </div>
            <dl className="grid">
              {Object.entries(p.datos).map(([k, v]) => (
                <div key={k} className="grid grid-cols-[8rem_1fr] gap-4 border-b border-chapa-2 py-3"><dt className="text-humo">{NOMBRES[k] ?? k.replace('_', ' ')}</dt><dd className="font-medium">{v}</dd></div>
              ))}
              <div className="grid grid-cols-[8rem_1fr] gap-4 border-b border-chapa-2 py-3"><dt className="text-humo">Devolución</dt><dd className="font-medium">14 días, sin montar y en su caja</dd></div>
            </dl>
            <Link to="/pregunta" state={{ mensaje: `¿Le vale la ${p.ref} a mi ${coche || 'coche'}?` }} viewTransition className="boton justify-self-start">Preguntar por esta pieza</Link>
          </div>
        )}
      </div>
      {!!p?.parecidas.length && (
        <section className="pagina pt-20">
          <h2 className="rotulo pb-6 text-2xl md:text-3xl">Más de {p.categoria.toLowerCase()}</h2>
          <div className="grid grid-cols-2 gap-x-4 gap-y-10 md:grid-cols-3 md:gap-x-6">{p.parecidas.map(x => <Tarjeta key={x.ref} pieza={x} coche={modelo} />)}</div>
        </section>
      )}
    </div>
  )
}
