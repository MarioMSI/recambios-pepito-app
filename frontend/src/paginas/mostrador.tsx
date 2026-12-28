import { useState } from 'react'
import { dia, foto, hora, pedir, type Devolucion } from '../api'
import { useDatos } from '../datos'
import { Pestañas, Puerta } from '../partes/puerta'

type Atencion = { id: string; cliente: string; mensaje: string; motivo: string; momento: string }
type Apunte = { momento: string; actor: string; accion: string; objeto: string; detalle: Record<string, string>; aprobado_por: string | null }
type Linea = { texto: string; ref: string | null; unidades: number; problema: string | null; nombre?: string; stock?: number }

export function Mostrador() { return <Puerta><Mesa /></Puerta> }

function Mesa() {
  const [vista, setVista] = useState<'devoluciones' | 'bandeja' | 'albaran' | 'registro'>('devoluciones')
  const devoluciones = useDatos<Devolucion[]>('/mostrador/devoluciones', 3000), bandeja = useDatos<Atencion[]>('/mostrador/bandeja', 5000)
  const porResolver = devoluciones.datos?.filter(d => d.estado === 'pendiente').length
  return (
    <div className="pagina pb-24 pt-8 md:pt-12">
      <h1 className="rotulo pb-6 text-[clamp(2rem,5vw,4.4rem)]">Mostrador</h1>
      <div className="sticky top-16 z-10 border-b border-chapa-2 bg-white">
        <Pestañas nombre="Tareas del mostrador" valor={vista} cambiar={setVista}
          opciones={[['devoluciones', 'Devoluciones', porResolver], ['bandeja', 'Por mirar', bandeja.datos?.length], ['albaran', 'Albarán'], ['registro', 'Quién hizo qué']]} />
      </div>
      <div id="panel" role="tabpanel" aria-labelledby={`p-${vista}`} className="pt-8">
        {vista === 'devoluciones' && <Devoluciones lista={devoluciones.datos} fallo={devoluciones.fallo} recargar={devoluciones.recargar} />}
        {vista === 'bandeja' && <Bandeja lista={bandeja.datos} />}
        {vista === 'albaran' && <Albaran />}
        {vista === 'registro' && <Registro />}
      </div>
    </div>
  )
}

const Nada = ({ children }: { children: React.ReactNode }) => <p className="max-w-[52ch] py-14 text-lg text-humo">{children}</p>

function Devoluciones({ lista, fallo, recargar }: { lista: Devolucion[] | null; fallo: string | null; recargar: () => Promise<void> }) {
  if (fallo) return <Nada>{fallo}</Nada>
  if (!lista) return <Nada>Cargando…</Nada>
  if (!lista.length) return <Nada>No hay devoluciones. Pide una desde el chat como Ana y aparecerá aquí sola.</Nada>
  const abiertas = lista.filter(d => d.estado === 'pendiente'), cerradas = lista.filter(d => d.estado !== 'pendiente')
  return (
    <div className="grid gap-14">
      {abiertas.length ? <ul className="grid gap-5">{abiertas.map(d => <Abierta key={d.id} d={d} recargar={recargar} />)}</ul> : <Nada>Todo resuelto. Cuando un cliente pida una devolución aparecerá aquí sola.</Nada>}
      {!!cerradas.length && (
        <section>
          <h2 className="rotulo border-b-2 border-tinta pb-3 text-xl">Resueltas</h2>
          <ul>{cerradas.map(d => (
            <li key={d.id} className="grid grid-cols-[3rem_1fr_auto] items-center gap-4 border-b border-chapa-2 py-3">
              <img src={foto(d.ref)} alt="" width="640" height="640" className="size-12 object-contain" />
              <span className="grid min-w-0"><span className="font-semibold">{d.pieza}</span><span className="text-humo">{d.cliente}, DEV-{d.id}{d.nota && `. ${d.nota}`}</span></span>
              <span className={`font-semibold ${d.estado === 'aprobada' ? 'text-verde' : 'text-rojo'}`}>{d.estado === 'aprobada' ? 'Aprobada' : 'Rechazada'}</span>
            </li>))}</ul>
        </section>
      )}
    </div>
  )
}

function Abierta({ d, recargar }: { d: Devolucion; recargar: () => Promise<void> }) {
  const [nota, setNota] = useState(''), [fallo, setFallo] = useState<string | null>(null), [va, setVa] = useState(false)
  const resolver = async (aprobar: boolean) => {
    setVa(true); setFallo(null)
    try { await pedir(`/mostrador/devoluciones/${d.id}`, 'POST', { aprobar, nota }); await recargar() } catch (e) { setFallo((e as Error).message); setVa(false) }
  }
  return (
    <li className="aparece grid gap-6 rounded-2xl bg-chapa p-5 md:grid-cols-[11rem_1fr_19rem] md:p-6">
      <img src={foto(d.ref)} alt="" width="640" height="640" className="size-28 rounded-xl bg-white object-contain p-2 md:size-44" />
      <div className="grid content-start gap-3">
        <div><h2 className="rotulo text-2xl">{d.pieza}</h2><p className="text-humo">{d.ref}, pedido {d.pedido}, {d.importe}</p></div>
        <p className="text-lg"><span className="font-semibold">{d.cliente}</span> dice «{d.motivo}»</p>
        <ul className="grid gap-1">
          <li>{d.montada ? 'La ha montado' : 'No la ha montado'}</li><li>{d.embalaje_original ? 'Conserva la caja' : 'No conserva la caja'}</li>
          <li className="text-humo">{d.desde_chat ? 'Preparada por el asistente' : 'Pedida en la tienda'} a las {hora(d.creada)}</li>
        </ul>
        {d.aviso && <p className="rounded-lg bg-senal px-4 py-3 font-semibold">{d.aviso}</p>}
      </div>
      <div className="grid content-end gap-3">
        <label className="grid gap-1"><span className="font-semibold">Mensaje para {d.cliente}</span><textarea className="campo min-h-24 resize-y" maxLength={300} value={nota} onChange={e => setNota(e.target.value)} placeholder="Tráela cuando quieras" /></label>
        {fallo && <p role="alert" className="font-medium text-rojo">{fallo}</p>}
        <div className="grid grid-cols-2 gap-2"><button className="boton" disabled={va} onClick={() => void resolver(true)}>Aprobar</button><button className="boton boton-claro" disabled={va} onClick={() => void resolver(false)}>Rechazar</button></div>
      </div>
    </li>
  )
}

function Bandeja({ lista }: { lista: Atencion[] | null }) {
  if (!lista) return <Nada>Cargando…</Nada>
  if (!lista.length) return <Nada>Nada que mirar. Aquí caen las conversaciones en las que el asistente no ha encontrado nada, ha retenido una respuesta o alguien ha intentado manipularlo.</Nada>
  return (
    <ul>{lista.map(a => (
      <li key={a.id} className="grid gap-x-6 gap-y-1 border-b border-chapa-2 py-4 md:grid-cols-[6rem_1fr_auto]">
        <span className="font-semibold">{a.cliente}</span><span className="text-lg">«{a.mensaje}»<span className="block text-base font-medium text-rojo">{a.motivo}</span></span><time className="text-humo">{dia(a.momento)}, {hora(a.momento)}</time>
      </li>))}</ul>
  )
}

const MUESTRA = `ALBARÁN 2026/0881  Distribuciones Levante
PF-201  Pastillas traseras Bosch      x 8
FA-310  Filtro de aceite Mann         x 20
BT-550  Batería Varta EFB 60 Ah       x 400
KX-777  Alfombrillas universales      x 5`

function Albaran() {
  const [texto, setTexto] = useState(MUESTRA), [lineas, setLineas] = useState<Linea[] | null>(null), [aviso, setAviso] = useState<string | null>(null)
  const buenas = lineas?.filter(l => !l.problema) ?? []
  const hacer = async (f: () => Promise<void>) => { setAviso(null); try { await f() } catch (e) { setAviso((e as Error).message) } }
  return (
    <div className="grid gap-10 lg:grid-cols-2">
      <div className="grid content-start gap-3">
        <label className="grid gap-2"><span className="text-lg font-semibold">Pega el albarán</span>
          <textarea className="campo min-h-60 resize-y font-mono text-sm leading-relaxed" value={texto} maxLength={4000} onChange={e => { setTexto(e.target.value); setLineas(null) }} /></label>
        <button className="boton justify-self-start" disabled={!texto.trim()} onClick={() => void hacer(async () => setLineas(await pedir('/mostrador/albaran', 'POST', { texto })))}>Leer líneas</button>
        <p className="max-w-[52ch] text-humo">Un albarán siempre tiene la misma forma. Se lee con una expresión regular, sin modelo ni coste.</p>
      </div>
      <div className="grid content-start gap-4">
        {aviso && <p role="status" className="rounded-lg bg-chapa px-4 py-3 font-semibold">{aviso}</p>}
        {lineas && !lineas.length && <Nada>No encuentro ninguna referencia en ese texto.</Nada>}
        {!!lineas?.length && (
          <>
            <ul>{lineas.map((l, i) => (
              <li key={i} className="grid grid-cols-[3rem_1fr_auto] items-center gap-4 border-b border-chapa-2 py-3">
                {l.nombre ? <img src={foto(l.ref!)} alt="" width="640" height="640" className="size-12 object-contain" /> : <span />}
                <span className="grid"><span className="font-semibold">{l.nombre ?? l.texto}</span>{l.problema ? <span className="font-medium text-rojo">{l.problema}</span> : <span className="text-humo">Hay {l.stock}, quedarán {l.stock! + l.unidades}</span>}</span>
                <span className={`rotulo cifras text-xl ${l.problema ? 'opacity-35' : ''}`}>{l.unidades > 0 && `+${l.unidades}`}</span>
              </li>))}</ul>
            <button className="boton justify-self-start" disabled={!buenas.length} onClick={() => void hacer(async () => {
              await pedir('/mostrador/albaran/aplicar', 'POST', { lineas: buenas.map(l => ({ ref: l.ref, unidades: l.unidades })) })
              setLineas(null); setAviso(buenas.length === 1 ? 'Entrada anotada, 1 línea.' : `Entrada anotada, ${buenas.length} líneas.`)
            })}>Dar entrada a {buenas.length === 1 ? '1 línea' : `${buenas.length} líneas`}</button>
          </>
        )}
      </div>
    </div>
  )
}

const ACCIONES: Record<string, string> = { 'devolucion.solicitar': 'Solicita', 'devolucion.aprobada': 'Aprueba', 'devolucion.rechazada': 'Rechaza', 'stock.entrada': 'Da entrada a', 'flag.cambiar': 'Cambia' }
function Registro() {
  const { datos } = useDatos<Apunte[]>('/mostrador/registro', 5000)
  if (!datos) return <Nada>Cargando…</Nada>
  if (!datos.length) return <Nada>Todavía no ha pasado nada. Cada devolución, entrada de género y cambio de configuración queda aquí con su responsable.</Nada>
  return (
    <ul>{datos.map((a, i) => (
      <li key={i} className="grid gap-x-6 border-b border-chapa-2 py-3 md:grid-cols-[9rem_1fr_1fr]">
        <time className="text-humo">{dia(a.momento)}, {hora(a.momento)}</time>
        <span><span className="font-semibold">{ACCIONES[a.accion] ?? a.accion} {a.objeto}</span>{a.detalle.unidades && `, ${a.detalle.unidades} unidades`}{a.detalle.activa && (a.detalle.activa === 'True' ? ', encendido' : ', apagado')}</span>
        <span className="text-humo">{a.aprobado_por && a.aprobado_por !== a.actor ? `Lo prepara el asistente y lo firma ${a.aprobado_por}` : a.actor}</span>
      </li>))}</ul>
  )
}
