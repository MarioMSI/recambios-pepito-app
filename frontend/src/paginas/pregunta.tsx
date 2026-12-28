import { useEffect, useLayoutEffect, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { Link, useLocation, useNavigate } from 'react-router'
import { dia, Fallo, foto, hora, pedir, type Mensaje, type Pedido, type Pendiente, type Pieza } from '../api'
import { useCharla, type Visto } from '../charla'
import { PiezaEnLinea } from '../partes/pieza'
import { useSesion } from '../sesion'

const IDEAS = ['Chirría al frenar', 'No me arranca por las mañanas', '¿Dónde está mi pedido?', 'Quiero devolver las pastillas PF-102']
type Foto = { pieza: string; estado: string; seguro: boolean; duda: string | null; origen: 'modelo' | 'ejemplo'; piezas: Pieza[]; vista: string }

export function Pregunta() {
  const { yo, coche, fallo: sinTienda } = useSesion()
  const c = useCharla(!!yo?.cliente), { state } = useLocation(), ir = useNavigate()
  const [texto, setTexto] = useState(''), [fotos, setFotos] = useState(false), [leida, setLeida] = useState<Foto | null>(null)
  const fin = useRef<HTMLDivElement>(null), enviado = useRef(false)
  const ocupado = c.vivo !== null
  const vacia = c.mensajes?.length === 0 && !ocupado && !leida

  useEffect(() => {
    const m = (state as { mensaje?: string } | null)?.mensaje
    if (!m || !c.mensajes || enviado.current) return
    enviado.current = true
    void ir('.', { replace: true, state: null })
    if (!c.pendiente) void c.enviar(m)
  }, [state, c, ir])
  useLayoutEffect(() => { if (!vacia) fin.current?.scrollIntoView({ block: 'end' }) }, [c.mensajes?.length, c.vivo, c.pendiente, leida, vacia])

  const mandar = (t: string) => { if (t.trim() && !ocupado && !c.pendiente) { setTexto(''); void c.enviar(t.trim()) } }

  return (
    <div className="pagina grid gap-x-14 lg:grid-cols-[minmax(0,1fr)_21rem]">
      <div className="flex min-h-[calc(100dvh-4rem)] flex-col">
        <div className="flex flex-1 flex-col gap-5 py-6" role="log" aria-label="Conversación">
          {sinTienda && <p className="m-auto text-lg">{sinTienda}</p>}
          {vacia && (
            <div className="my-auto grid gap-8 py-10">
              <h1 className="rotulo text-[clamp(2rem,4.6vw,4rem)]">Hola, {yo?.cliente?.nombre}. ¿Qué le pasa al coche?</h1>
              <ul className="grid gap-px overflow-hidden rounded-xl bg-chapa-2 sm:grid-cols-2">
                {IDEAS.map(i => <li key={i} className="grid"><button onClick={() => mandar(i)} className="min-h-16 bg-chapa px-5 py-4 text-left text-lg font-semibold transition-colors hover:bg-senal">{i}</button></li>)}
              </ul>
            </div>
          )}
          {!vacia && c.mensajes?.map((m, i) => <Globo key={`${m.momento}-${i}`} m={m} />)}
          {leida && <FotoLeida f={leida} />}
          {ocupado && (
            <div className="grid max-w-[60ch] gap-1">
              {c.vivo ? <p className="text-lg">{c.vivo}</p> : <p className="late text-lg text-humo" role="status">{c.haciendo}…</p>}
            </div>
          )}
          {c.pendiente && <Confirmar d={c.pendiente} responder={si => void c.confirmar(si)} />}
          {c.espera && !ocupado && <p className="flex items-center gap-2 font-medium" role="status"><span className="late size-2.5 rounded-full bg-senal ring-2 ring-tinta" />Esperando al mostrador. <Link to="/mostrador" className="underline underline-offset-4">Ir a resolverla</Link></p>}
          {c.fallo && <p role="alert" className="rounded-lg bg-[#fdeceb] px-4 py-3 font-medium text-rojo">{c.fallo}</p>}
          <div ref={fin} className="scroll-mb-40" />
        </div>
        <div className="sticky bottom-0 -mx-2 bg-white px-2 pb-[max(1rem,env(safe-area-inset-bottom))] pt-2">
          {fotos && <ElegirFoto listo={f => { setLeida(f); setFotos(false) }} />}
          <form onSubmit={(e: FormEvent) => { e.preventDefault(); mandar(texto) }} className="flex items-center gap-1.5 rounded-xl bg-chapa p-1.5 focus-within:ring-2 focus-within:ring-tinta">
            <button type="button" onClick={() => setFotos(f => !f)} aria-expanded={fotos} className="min-h-12 rounded-lg px-3 font-semibold hover:bg-chapa-2">Foto</button>
            <label htmlFor="mensaje" className="sr-only">Tu mensaje</label>
            <input id="mensaje" value={texto} onChange={e => setTexto(e.target.value)} maxLength={1500} autoComplete="off" disabled={!!c.pendiente}
              placeholder={c.pendiente ? 'Contesta arriba para seguir' : 'Escribe aquí'} className="min-h-12 min-w-0 flex-1 bg-transparent px-2 text-lg outline-none placeholder:text-humo" />
            <button className="boton min-h-12" disabled={ocupado || !!c.pendiente || !texto.trim()}>Enviar</button>
          </form>
        </div>
      </div>
      <aside className="hidden self-start py-8 lg:sticky lg:top-16 lg:grid lg:gap-8">
        <div className="grid gap-1"><p className="text-sm text-humo">Tu coche</p><p className="font-semibold">{coche || 'Sin elegir'}</p></div>
        <Mirado visto={c.visto} />
        {yo?.proveedor === 'aula' && <p className="text-sm text-humo">Modo aula. Contesta un cerebro de reglas, sin modelo de lenguaje ni coste.</p>}
        {!vacia && <button className="justify-self-start font-semibold underline underline-offset-4" onClick={() => { setLeida(null); void c.nueva() }}>Empezar de nuevo</button>}
      </aside>
    </div>
  )
}

function Globo({ m }: { m: Mensaje }) {
  if (m.rol === 'cliente') return <p className="aparece max-w-[46ch] self-end rounded-2xl rounded-br-md bg-tinta px-4 py-2.5 text-lg text-white">{m.texto}</p>
  if (m.rol === 'mostrador') return (
    <div className="aparece grid max-w-[60ch] gap-1 rounded-xl bg-senal px-5 py-4">
      <p className="flex justify-between gap-4 font-semibold"><span>Pepito, del mostrador</span><time className="font-normal">{hora(m.momento)}</time></p>
      <p className="text-lg">{m.texto}</p>
    </div>
  )
  return (
    <div className="grid max-w-[60ch] gap-3">
      <p className="text-lg">{m.texto}</p>
      {!!m.piezas?.length && <div className="aparece grid gap-2">{m.piezas.slice(0, 3).map(p => <PiezaEnLinea key={p.ref} pieza={p} />)}</div>}
      {!!m.pedidos?.length && <div className="aparece grid gap-2">{m.pedidos.map(p => <PedidoEnLinea key={p.id} p={p} />)}</div>}
    </div>
  )
}

function PedidoEnLinea({ p }: { p: Pedido }) {
  return (
    <div className="grid gap-2 rounded-xl bg-chapa px-4 py-3">
      <p className="flex flex-wrap justify-between gap-x-4"><span className="font-semibold">{p.id}</span><span className="text-humo">{p.entregado ? `Entregado el ${dia(p.entregado)}` : p.estado === 'preparando' ? 'Lo estamos preparando' : p.estado}</span></p>
      {p.lineas.map(l => (
        <p key={l.ref} className="flex items-center gap-3"><img src={foto(l.ref)} alt="" width="640" height="640" className="size-10 object-contain" />{l.nombre}{l.devolucion && <span className="ml-auto text-sm font-semibold">Devolución {l.devolucion}</span>}</p>
      ))}
    </div>
  )
}

function Confirmar({ d, responder }: { d: Pendiente; responder: (si: boolean) => void }) {
  return (
    <section className="aparece grid max-w-[34rem] gap-4 rounded-2xl p-5 ring-2 ring-tinta" aria-label="Confirmar la devolución">
      <h2 className="rotulo text-xl">¿Solicito esta devolución?</h2>
      <div className="flex items-center gap-4"><img src={foto(d.ref)} alt="" width="640" height="640" className="size-20 rounded-lg bg-chapa object-contain p-1.5" /><p className="grid"><span className="font-semibold">{d.pieza}</span><span className="text-humo">Pedido {d.pedido}, {d.importe}</span></p></div>
      <p>{d.montada ? 'Montada' : 'Sin montar'} y {d.embalaje_original ? 'con su caja original' : 'sin la caja original'}. La revisa una persona antes de devolverte nada.</p>
      <div className="flex flex-wrap gap-2"><button className="boton" onClick={() => responder(true)}>Sí, solicítala</button><button className="boton boton-claro" onClick={() => responder(false)}>No, déjalo</button></div>
    </section>
  )
}

function Mirado({ visto }: { visto: Visto | null }) {
  if (!visto?.razon) return <div className="grid gap-1"><p className="text-sm text-humo">Lo que miro</p><p>Cuando preguntes verás aquí de dónde saco la respuesta y qué descarto.</p></div>
  const lista = (titulo: string, hijos: ReactNode) => <div className="grid gap-2"><h2 className="font-semibold">{titulo}</h2><ul className="grid gap-2">{hijos}</ul></div>
  return (
    <div className="grid gap-5">
      <div className="grid gap-1"><p className="text-sm text-humo">Lo que he entendido</p><p className="font-semibold">{visto.razon}</p></div>
      {visto.usados.length > 0 && lista('Me baso en', visto.usados.map(d => <li key={d.id} className="border-l-4 border-senal pl-3 leading-snug">{d.titulo}<span className="block text-sm text-humo">{d.fuente}</span></li>))}
      {visto.descartados.length > 0 && lista('He descartado', visto.descartados.map(d => <li key={d.id} className="border-l-4 border-chapa-2 pl-3 leading-snug text-humo"><s>{d.titulo}</s><span className="block text-sm font-medium text-rojo">{d.motivo}</span></li>))}
      {visto.respaldo && <p className="text-sm text-humo">El modelo no ha contestado y ha seguido el respaldo.</p>}
    </div>
  )
}

function ElegirFoto({ listo }: { listo: (f: Foto) => void }) {
  const [fallo, setFallo] = useState<string | null>(null), [leyendo, setLeyendo] = useState(false)
  const leer = async (archivo: Blob) => {
    setLeyendo(true); setFallo(null)
    const cuerpo = new FormData(); cuerpo.append('archivo', archivo, 'foto')
    try { listo({ ...await pedir<Omit<Foto, 'vista'>>('/foto', 'POST', cuerpo), vista: URL.createObjectURL(archivo) }) } catch (e) { setFallo((e as Fallo).message) }
    setLeyendo(false)
  }
  return (
    <div className="aparece mb-2 grid gap-3 rounded-xl bg-white p-4 shadow-[0_0_0_1.5px_var(--color-chapa-2),0_-12px_40px_rgb(0_0_0/0.08)]">
      <div className="flex flex-wrap items-center gap-3">
        <label className="boton focus-within:outline-3">{leyendo ? 'Mirando la foto…' : 'Subir una foto'}<input type="file" accept="image/jpeg,image/png,image/webp" className="sr-only" disabled={leyendo} onChange={e => { const f = e.target.files?.[0]; if (f) void leer(f) }} /></label>
        <span className="text-humo">o prueba con un ejemplo</span>
        {['pastillas', 'disco', 'borrosa'].map(n => (
          <button key={n} disabled={leyendo} aria-label={`Ejemplo, ${n}`} onClick={() => void fetch(`/ejemplos/${n}.jpg`).then(r => r.blob()).then(leer)} className="overflow-hidden rounded-lg ring-tinta transition hover:ring-2">
            <img src={`/ejemplos/${n}.jpg`} alt="" width="720" height="720" className="size-14" />
          </button>
        ))}
      </div>
      {fallo && <p role="alert" className="font-medium text-rojo">{fallo}</p>}
    </div>
  )
}

function FotoLeida({ f }: { f: Foto }) {
  return (
    <div className="aparece grid gap-3 [&>:not(img)]:max-w-[60ch]">
      <img src={f.vista} alt="Tu foto" className="size-40 self-end justify-self-end rounded-2xl rounded-br-md object-cover" />
      <p className="text-lg">{f.seguro ? `Veo ${f.pieza.toLowerCase()}. ${f.estado}.` : f.duda}</p>
      {f.piezas.map(p => <PiezaEnLinea key={p.ref} pieza={p} />)}
      {f.origen === 'ejemplo' && <p className="text-sm text-humo">Es una foto de ejemplo y la respuesta está preparada. Con un modelo con visión se lee cualquier foto.</p>}
    </div>
  )
}
