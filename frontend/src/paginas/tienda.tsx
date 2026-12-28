import { useDeferredValue, useMemo, useState } from 'react'
import { type Pieza } from '../api'
import { useDatos } from '../datos'
import { Tarjeta } from '../partes/pieza'
import { useSesion } from '../sesion'

const COCHES = ['Seat Ibiza 1.2 TSI 2015', 'Seat León 1.4 TSI 2017', 'VW Polo 1.0 TSI 2019', 'VW Golf 1.6 TDI 2014', 'Skoda Fabia 1.0 TSI 2018']

export function SelectorCoche() {
  const { coche, cambiarCoche } = useSesion()
  const opciones = coche && !COCHES.includes(coche) ? [coche, ...COCHES] : COCHES
  return (
    <label className="grid gap-1">
      <span className="text-sm font-semibold">Tu coche</span>
      <select className="campo cursor-pointer font-semibold" value={coche} onChange={e => cambiarCoche(e.target.value)}>
        <option value="">Todos los coches</option>{opciones.map(c => <option key={c}>{c}</option>)}
      </select>
    </label>
  )
}

export function Tienda() {
  const { coche } = useSesion()
  const [busca, setBusca] = useState(''), [categoria, setCategoria] = useState(''), [solo, setSolo] = useState(true)
  const texto = useDeferredValue(busca.trim().length > 2 ? busca.trim() : '')
  const { datos, fallo, recargar } = useDatos<Pieza[]>(`/piezas?coche=${encodeURIComponent(coche)}&busca=${encodeURIComponent(texto)}`)
  const modelo = coche.split(' ').slice(0, 2).join(' ')
  const categorias = useMemo(() => [...new Set(datos?.map(p => p.categoria))], [datos])
  const valen = datos?.filter(p => !coche || !solo || p.compatible !== false)
  const vistas = valen?.filter(p => !categoria || p.categoria === categoria)
  const fuera = (datos?.length ?? 0) - (valen?.length ?? 0)

  return (
    <div className="pb-24">
      <div className="pagina pb-6 pt-8 md:pb-8 md:pt-14">
        <h1 className="rotulo text-[clamp(2rem,5vw,4.4rem)]">{coche ? <>Piezas para tu {modelo}</> : 'Todas las piezas'}</h1>
      </div>
      <div className="border-y border-chapa-2 bg-white/95 backdrop-blur-sm md:sticky md:top-16 md:z-20">
        <div className="pagina grid gap-3 py-4 md:grid-cols-[17rem_1fr]">
          <SelectorCoche />
          <label className="grid gap-1">
            <span className="text-sm font-semibold">Qué buscas</span>
            <input type="search" className="campo" value={busca} onChange={e => { setBusca(e.target.value); setCategoria('') }} placeholder="Una pieza, una referencia o lo que le pasa al coche" maxLength={200} />
          </label>
          <div className="-mx-1 flex gap-2 overflow-x-auto px-1 py-1 [scrollbar-width:none] md:col-span-2 md:flex-wrap" role="group" aria-label="Categoría">
            {['', ...categorias].map(c => (
              <button key={c} onClick={() => setCategoria(c)} aria-pressed={categoria === c}
                className={`min-h-10 shrink-0 rounded-lg px-3.5 font-medium transition-colors ${categoria === c ? 'bg-tinta text-white' : 'bg-chapa hover:bg-chapa-2'}`}>{c || 'Todo'}</button>
            ))}
          </div>
        </div>
      </div>
      <div className="pagina pt-8">
        {fallo && <div className="grid justify-items-start gap-3 py-16"><p className="text-lg">{fallo}</p><button className="boton" onClick={() => void recargar()}>Volver a intentarlo</button></div>}
        {!datos && !fallo && <div className="grid grid-cols-2 gap-x-4 gap-y-10 md:grid-cols-3 lg:grid-cols-4" aria-label="Cargando">{Array.from({ length: 8 }, (_, i) => <div key={i} className="late aspect-[4/5] rounded-xl bg-chapa" />)}</div>}
        {vistas && (
          <>
            <p className="pb-5 text-humo" role="status">
              {vistas.length === 1 ? '1 pieza' : `${vistas.length} piezas`}{coche && solo && fuera > 0 && `. He quitado ${fuera} que no le ${fuera === 1 ? 'vale' : 'valen'}.`}
              {coche && fuera > 0 && <button className="ml-2 min-h-9 font-semibold text-tinta underline underline-offset-4" onClick={() => setSolo(false)}>Verlas también</button>}
              {coche && !solo && <button className="ml-2 min-h-9 font-semibold text-tinta underline underline-offset-4" onClick={() => setSolo(true)}>Ver solo las que le valen</button>}
            </p>
            {vistas.length === 0 && <p className="py-12 text-lg">No tengo nada con eso. Prueba a contar qué le pasa al coche, por ejemplo «chirría al frenar».</p>}
            <div className="grid grid-cols-2 gap-x-4 gap-y-10 md:grid-cols-3 md:gap-x-6 lg:grid-cols-4">
              {vistas.map(p => <Tarjeta key={p.ref} pieza={p} coche={modelo} />)}
            </div>
          </>
        )}
      </div>
    </div>
  )
}
