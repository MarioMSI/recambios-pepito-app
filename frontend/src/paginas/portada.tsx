import Lenis from 'lenis'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router'
import { type Pieza } from '../api'
import { useDatos } from '../datos'
import { existencias } from '../partes/pieza'
import { Recorrido } from '../partes/recorrido'
import { fotogramaEn, lim, paso, Secuencia, VERTICAL } from '../partes/secuencia'
import { Temario } from '../partes/temario'
import { useSesion } from '../sesion'

/** [avance del scroll, fotograma]. En cada parada la pieza se mueve un poco, para que no parezca una foto. */
const CLAVES = [[0, 0], [0.05, 6], [0.22, 43], [0.29, 46], [0.4, 59], [0.49, 62], [0.58, 78], [0.67, 82], [0.76, 95], [0.84, 97], [0.97, 119], [1, 119]] as const
const PARADAS = [
  { ref: 'DF-110', dentro: 0.38, fuera: 0.52, sintoma: 'El volante vibra al frenar', porque: 'Un disco deformado empuja la pastilla en cada vuelta y lo notas en las manos.' },
  { ref: 'PF-101', dentro: 0.56, fuera: 0.7, sintoma: 'Chirría al frenar', porque: 'Es el aviso de que a la pastilla le queda poco material.' },
  { ref: 'AM-810', dentro: 0.74, fuera: 0.87, sintoma: 'Rebota en los baches', porque: 'El amortiguador ya no frena al muelle y el coche sigue botando.' },
]
const PRUEBAS = ['No me arranca por las mañanas', 'Chirría al frenar', 'El limpiaparabrisas deja rayas']

export function Portada() {
  const { coche } = useSesion()
  const { datos } = useDatos<Pieza[]>(`/piezas?coche=${encodeURIComponent(coche)}`)
  const quieto = useRef(matchMedia('(prefers-reduced-motion: reduce)').matches).current
  return (
    <>
      {quieto ? <Quieta piezas={datos} /> : <Rueda piezas={datos} />}
      <Recorrido />
      <Temario />
    </>
  )
}

function Buscador() {
  const [texto, setTexto] = useState('')
  const ir = useNavigate()
  const lanzar = (t: string) => { if (t.trim()) void ir('/pregunta', { state: { mensaje: t.trim() }, viewTransition: true }) }
  return (
    <div className="grid min-w-0 gap-3">
      <form onSubmit={(e: FormEvent) => { e.preventDefault(); lanzar(texto) }} className="flex max-w-xl gap-2 rounded-xl bg-white p-1.5 focus-within:ring-3 focus-within:ring-tinta">
        <label htmlFor="sintoma" className="sr-only">Qué le pasa al coche</label>
        <input id="sintoma" value={texto} onChange={e => setTexto(e.target.value)} placeholder="Hace un ruido al frenar…" maxLength={300} autoComplete="off"
          className="min-h-12 min-w-0 flex-1 bg-transparent px-3 text-lg outline-none placeholder:text-humo" />
        <button className="boton min-h-12">Preguntar</button>
      </form>
      <ul className="flex flex-wrap gap-x-5 gap-y-1">
        {PRUEBAS.map((p, i) => <li key={p} className={i === 2 ? 'hidden md:block' : ''}><button onClick={() => lanzar(p)} className="min-h-9 text-left font-medium underline decoration-black/35 underline-offset-4 hover:decoration-black">{p}</button></li>)}
      </ul>
    </div>
  )
}

const Titular = () => <h1 className="rotulo text-[clamp(1.95rem,4.5vw,4.6rem)]">Cuéntanos qué suena. Te decimos qué pieza es.</h1>

function DatosPieza({ parada, pieza }: { parada: typeof PARADAS[number]; pieza?: Pieza }) {
  return (
    <>
      <h2 className="rotulo text-[clamp(1.75rem,3.6vw,3.5rem)]">{parada.sintoma}</h2>
      <p className="max-w-[38ch] text-lg md:text-xl">{parada.porque}</p>
      {pieza && (
        <Link to={`/tienda/${pieza.ref}`} viewTransition className="group mt-1 flex max-w-md items-end justify-between gap-6 border-t-2 border-tinta pt-3">
          <span className="grid"><span className="font-semibold">{pieza.nombre}</span><span>{existencias(pieza.stock)}</span></span>
          <span className="rotulo cifras text-2xl underline decoration-transparent decoration-2 underline-offset-8 transition-colors group-hover:decoration-tinta md:text-3xl">{pieza.precio}</span>
        </Link>
      )}
    </>
  )
}

function Rueda({ piezas }: { piezas: Pieza[] | null }) {
  const pista = useRef<HTMLElement>(null), lienzo = useRef<HTMLCanvasElement>(null)
  const [lista, setLista] = useState(false)

  useEffect(() => {
    const seccion = pista.current!, cv = lienzo.current!, mq = matchMedia(VERTICAL)
    const capas = [...seccion.querySelectorAll<HTMLElement>('[data-dentro]')]
    const lenis = new Lenis({ lerp: 0.12 })
    let sec: Secuencia, f = 0, id = 0
    // En vertical el neumático acaba al 69 % del alto. Se sube lo justo para que no toque el titular.
    const heroe = capas[0]!.firstElementChild as HTMLElement
    let hueco = 0
    const medir = () => { hueco = mq.matches ? Math.max(0, innerHeight * 0.69 - (innerHeight - heroe.offsetHeight - 40)) : 0 }
    medir(); addEventListener('resize', medir); void document.fonts.ready.then(medir)
    const montar = () => { sec?.fin(); sec = new Secuencia(cv, `/rueda/${mq.matches ? 'm' : 'd'}/`, 120, () => setLista(true)); if (scrollY > 40) sec.sigue() }
    montar()
    mq.addEventListener('change', montar)
    const tic = (t: number) => {
      lenis.raf(t)
      const r = seccion.getBoundingClientRect()
      if (r.bottom > 0) {
        const p = lim(-r.top / (r.height - innerHeight))
        if (p > 0.004) sec.sigue()
        const destino = fotogramaEn(CLAVES, p)
        f += (destino - f) * (Math.abs(destino - f) > 40 ? 1 : 0.22)
        sec.ir(f, hueco * (1 - paso(0.03, 0.2, p)))
        for (const c of capas) {
          const a = Number(c.dataset.dentro), b = Number(c.dataset.fuera), m = 0.035
          const o = (a <= 0 ? 1 : paso(a, a + m, p)) * (b >= 1 ? 1 : 1 - paso(b - m, b, p))
          c.style.opacity = String(o)
          c.style.transform = `translateY(${(p < (a + b) / 2 ? 1 : -1) * (1 - o) * 2.2}rem)`
          c.inert = o < 0.5
        }
      }
      id = requestAnimationFrame(tic)
    }
    id = requestAnimationFrame(tic)
    return () => { cancelAnimationFrame(id); lenis.destroy(); sec.fin(); mq.removeEventListener('change', montar); removeEventListener('resize', medir) }
  }, [])

  const capa = 'pagina absolute inset-x-0 grid grid-cols-[minmax(0,1fr)] gap-4 will-change-[opacity,transform]'
  const lado = 'bottom-[max(2rem,env(safe-area-inset-bottom))] md:bottom-auto md:top-1/2 md:-translate-y-0'
  return (
    <section ref={pista} className="relative h-[720vh] bg-senal" aria-label="Una rueda que se desmonta">
      <div className="sticky top-0 h-svh overflow-hidden">
        <canvas ref={lienzo} aria-hidden="true" className={`absolute inset-0 size-full transition-opacity duration-500 ${lista ? '' : 'opacity-0'}`} />
        <div data-dentro="0" data-fuera="0.11" className={`${capa} bottom-[max(1.5rem,env(safe-area-inset-bottom))] md:bottom-auto md:top-[max(7rem,24svh)]`}>
          <div className="grid min-w-0 gap-4 md:max-w-[46%] md:gap-8"><Titular /><Buscador /></div>
        </div>
        <div data-dentro="0.18" data-fuera="0.32" className={`${capa} bottom-[max(2.5rem,9svh)]`}>
          <h2 className="rotulo text-[clamp(1.75rem,4.2vw,4.2rem)] md:max-w-[17ch]">El ruido viene de una de estas piezas</h2>
        </div>
        {PARADAS.map(p => (
          <div key={p.ref} data-dentro={p.dentro} data-fuera={p.fuera} className={`${capa} ${lado}`}>
            <div className="grid gap-4 md:-mt-[9rem] md:max-w-[42%]"><DatosPieza parada={p} pieza={piezas?.find(x => x.ref === p.ref)} /></div>
          </div>
        ))}
        <div data-dentro="0.955" data-fuera="1" className={`${capa} bottom-[max(1.5rem,env(safe-area-inset-bottom))] md:inset-y-0 md:content-center`}>
          <div className="grid justify-items-start gap-4 md:flex md:items-center md:justify-between">
            <h2 className="rotulo text-[clamp(1.75rem,3.4vw,3.4rem)] md:max-w-[8ch]">Y todo vuelve a su sitio</h2>
            <Link to="/tienda" viewTransition className="boton min-h-13 px-6 text-lg">Ver las piezas</Link>
          </div>
        </div>
      </div>
    </section>
  )
}

/** Con «reducir movimiento», la misma historia sin escena. */
function Quieta({ piezas }: { piezas: Pieza[] | null }) {
  return (
    <section className="bg-senal pb-20 pt-28">
      <div className="pagina grid gap-16">
        <div className="grid items-center gap-10 md:grid-cols-2">
          <div className="grid gap-8"><Titular /><Buscador /></div>
          <img src="/rueda/m/119.webp" alt="Rueda con su amortiguador" width="720" height="1280" className="mx-auto max-h-[70svh] w-auto" />
        </div>
        {PARADAS.map(p => (
          <div key={p.ref} className="grid items-center gap-8 md:grid-cols-2">
            <img src={`/piezas/${p.ref}.webp`} alt="" width="640" height="640" className="mx-auto w-full max-w-sm" />
            <div className="grid gap-4"><DatosPieza parada={p} pieza={piezas?.find(x => x.ref === p.ref)} /></div>
          </div>
        ))}
      </div>
    </section>
  )
}
