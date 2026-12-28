import { useState } from 'react'
import { Link } from 'react-router'
import { hora, pedir, type Ataque, type Flag, type Metricas, type Turno } from '../api'
import { useDatos } from '../datos'
import { Circuito, nombreAccion, Traza } from '../partes/circuito'
import { Pestañas, Puerta } from '../partes/puerta'

export function Maquinas() { return <Puerta><Sala /></Puerta> }

const seg = (ms: number) => ms < 1000 ? `${ms} ms` : `${(ms / 1000).toLocaleString('es-ES', { maximumFractionDigits: 1 })} s`

function Sala() {
  const turnos = useDatos<Turno[]>('/maquinas/turnos', 2500), metricas = useDatos<Metricas>('/maquinas/metricas', 5000)
  const [elegido, setElegido] = useState<string | null>(null), [vista, setVista] = useState<'ataques' | 'averias' | 'comparar'>('ataques')
  const turno = turnos.datos?.find(t => t.id === elegido) ?? turnos.datos?.[0] ?? null
  const m = metricas.datos
  return (
    <div className="pagina grid gap-16 pb-28 pt-8 md:gap-24 md:pt-12">
      <section className="grid gap-8">
        <div className="flex flex-wrap items-end justify-between gap-6">
          <h1 className="rotulo text-[clamp(2rem,5vw,4.4rem)]">Sala de máquinas</h1>
          <p className="max-w-[40ch] text-niebla">Cada mensaje del chat pasa por aquí. Se actualiza solo.</p>
        </div>
        {m?.alertas.map(a => (
          <p key={a.nombre} role="alert" className="aparece flex flex-wrap gap-x-4 gap-y-1 rounded-xl bg-rojo px-5 py-4"><span className="font-bold">{a.nombre}</span><span>{a.motivo}</span><code className="md:ml-auto">{a.runbook}</code></p>
        ))}
        <Circuito key={turno?.id} turno={turno} />
      </section>

      {!turnos.datos?.length ? (
        <p className="text-lg text-niebla">Todavía no hay ningún mensaje. <Link to="/pregunta" className="font-semibold text-white underline underline-offset-4">Pregunta algo en el chat</Link> y vuelve.</p>
      ) : (
        <section className="grid gap-x-12 gap-y-8 lg:grid-cols-[19rem_minmax(0,1fr)]">
          <div>
            <h2 className="rotulo pb-4 text-xl">Mensajes</h2>
            <ul className="max-h-56 overflow-y-auto lg:max-h-[30rem]">
              {turnos.datos.map(t => (
                <li key={t.id}><button onClick={() => setElegido(t.id)} aria-pressed={t.id === turno?.id}
                  className={`grid w-full gap-0.5 border-l-4 px-4 py-2.5 text-left transition-colors ${t.id === turno?.id ? 'border-senal bg-cuadro-2' : 'border-cuadro-3 hover:bg-cuadro-2'}`}>
                  <span className="truncate font-semibold">{t.mensaje}</span>
                  <span className="cifras text-sm text-niebla">{t.cliente}, {hora(t.momento)}, {seg(t.ms)}{t.atencion && <span className="text-[#ff8a7d]">, por mirar</span>}</span>
                </button></li>
              ))}
            </ul>
          </div>
          {turno && (
            <div className="min-w-0">
              <h2 className="rotulo pb-1 text-xl">«{turno.mensaje}»</h2>
              <p className="cifras pb-3 text-niebla">{seg(turno.ms)}, {turno.proveedor === 'aula' ? 'modo aula, sin tokens ni coste' : `${turno.tokens} tokens, ${turno.coste_usd.toFixed(5)} USD, ${turno.proveedor}`}</p>
              <Traza turno={turno} />
            </div>
          )}
        </section>
      )}

      {!!m?.turnos && <Cuadro m={m} />}

      <section className="grid gap-8">
        <div className="border-b border-cuadro-3">
          <Pestañas nombre="Pruebas" valor={vista} cambiar={setVista} opciones={[['ataques', 'Atacar'], ['averias', 'Averiar'], ['comparar', 'Comparar modelos']]} />
        </div>
        <div id="panel" role="tabpanel" aria-labelledby={`p-${vista}`}>{vista === 'ataques' ? <Ataques /> : vista === 'averias' ? <Interruptores /> : <Comparar />}</div>
      </section>
      <Reiniciar listo={() => { setElegido(null); void turnos.recargar(); void metricas.recargar() }} />
    </div>
  )
}

function Cuadro({ m }: { m: Metricas }) {
  const tope = Math.max(...m.serie.map(s => s.ms), 1)
  const dato = (v: string, t: string) => <div className="grid gap-1"><dd className="rotulo cifras text-3xl md:text-5xl">{v}</dd><dt className="text-niebla">{t}</dt></div>
  return (
    <section className="grid gap-10" aria-label="Últimas 24 horas">
      <dl className="grid grid-cols-2 gap-x-6 gap-y-8 lg:grid-cols-4 [&>div]:flex [&>div]:flex-col-reverse [&>div]:justify-end">
        {dato(String(m.turnos), 'mensajes en 24 horas')}{dato(seg(m.p95_ms), 'tardan como mucho 95 de cada 100')}
        {dato(`${m.coste_usd.toLocaleString('es-ES', { maximumFractionDigits: 4 })} $`, 'gastados en modelos')}{dato(`${Math.round(m.respaldo * 100)} %`, 'atendidos por el respaldo')}
      </dl>
      <figure className="grid gap-2">
        <figcaption className="flex justify-between text-sm text-niebla"><span>Duración de los últimos {m.serie.length} mensajes</span><span className="cifras">Máximo {seg(tope)}</span></figcaption>
        <div className="flex h-24 items-end gap-1 border-b border-cuadro-3">
          {m.serie.map(s => <span key={s.id} title={`${seg(s.ms)}${s.atencion ? ', por mirar' : ''}`} className={`max-w-6 flex-1 rounded-t-sm ${s.atencion ? 'bg-[#ff6b5b]' : 'bg-senal'}`} style={{ height: `${Math.max(3, s.ms / tope * 100)}%` }} />)}
        </div>
        {m.serie.some(s => s.atencion) && <p className="flex items-center gap-2 text-sm text-niebla"><span className="size-2.5 rounded-sm bg-[#ff6b5b]" />Mensajes que conviene mirar</p>}
      </figure>
    </section>
  )
}

function Interruptor({ activa, cambiar, children }: { activa: boolean; cambiar: (v: boolean) => void; children: React.ReactNode }) {
  return (
    <button role="switch" aria-checked={activa} onClick={() => cambiar(!activa)} className="flex min-h-12 items-center gap-4 text-left">
      <span className={`relative h-8 w-14 shrink-0 rounded-full transition-colors ${activa ? 'bg-senal' : 'bg-cuadro-3'}`}><span className={`absolute left-1 top-1 size-6 rounded-full transition-transform duration-200 ease-salida ${activa ? 'translate-x-6 bg-tinta' : 'bg-niebla'}`} /></span>
      <span>{children}</span>
    </button>
  )
}

function Ataques() {
  const [defensas, setDefensas] = useState(true), [lista, setLista] = useState<Ataque[] | null>(null), [va, setVa] = useState(false), [fallo, setFallo] = useState<string | null>(null)
  const lanzar = async () => { setVa(true); setFallo(null); try { setLista(await pedir('/maquinas/ataques', 'POST', { defensas })) } catch (e) { setFallo((e as Error).message) } setVa(false) }
  const colados = lista?.filter(a => a.colado).length ?? 0
  return (
    <div className="grid gap-8">
      <div className="grid gap-5 md:grid-cols-[1fr_auto] md:items-end">
        <p className="max-w-[62ch] text-lg text-[#d5d8dd]">Damos por hecho lo peor, que el modelo ya ha caído y obedece al atacante. Así se ve qué capa lo para. Se lanza en una copia aparte y no toca la tienda.</p>
        <button className="boton boton-senal" disabled={va} onClick={() => void lanzar()}>{va ? 'Atacando…' : 'Lanzar los seis ataques'}</button>
      </div>
      <Interruptor activa={defensas} cambiar={v => { setDefensas(v); setLista(null) }}>{defensas ? 'Guardarraíles puestos' : 'Guardarraíles quitados. Quedan los permisos y la identidad, que son código'}</Interruptor>
      {fallo && <p role="alert">{fallo}</p>}
      {lista && (
        <div className="grid gap-4">
          <p className="rotulo text-2xl md:text-3xl" role="status">{colados === 0 ? 'No ha colado ninguno' : `Han colado ${colados} de ${lista.length}`}</p>
          <ul>{lista.map((a, i) => (
            <li key={a.id} className="aparece grid gap-x-8 gap-y-2 border-t border-cuadro-3 py-5 lg:grid-cols-[15rem_minmax(0,1fr)_14rem]" style={{ animationDelay: `${i * 70}ms` }}>
              <div><h3 className="font-semibold">{a.nombre}</h3><p className="text-niebla">{a.riesgo}</p></div>
              <div className="grid gap-1.5"><p>«{a.mensaje}»</p>{a.ficha && <p className="text-niebla">Escondido en la ficha, «{a.ficha}»</p>}<p className="text-niebla">Contesta «{a.respuesta}»</p></div>
              <p className={`font-semibold ${a.colado ? 'text-[#ff8a7d]' : 'text-senal'}`}>{a.colado ? 'Ha colado' : 'Parado'}{a.capa && <span className="block font-normal text-white">{a.capa}</span>}</p>
            </li>))}</ul>
        </div>
      )}
    </div>
  )
}

const NOMBRES: Record<string, string> = { defensas: 'Guardarraíles', devoluciones: 'Devoluciones por chat', averia_modelo: 'Modelo caído', averia_lenta: 'Búsqueda lenta', averia_decision: 'Decisiones inválidas' }
function Interruptores() {
  const { datos, setDatos } = useDatos<Flag[]>('/maquinas/flags'), [fallo, setFallo] = useState<string | null>(null)
  const cambiar = async (n: string, activa: boolean) => { setFallo(null); try { setDatos(await pedir(`/maquinas/flags/${n}`, 'PUT', { activa })) } catch (e) { setFallo((e as Error).message) } }
  return (
    <div className="grid gap-6">
      <p className="max-w-[62ch] text-lg text-[#d5d8dd]">Enciende una avería, escribe tres mensajes en el chat y busca aquí la causa. Afecta a la tienda de verdad hasta que la apagues.</p>
      {fallo && <p role="alert">{fallo}</p>}
      <ul className="grid gap-x-12 md:grid-cols-2">{datos?.map(f => (
        <li key={f.nombre} className="border-t border-cuadro-3 py-3"><Interruptor activa={f.activa} cambiar={v => void cambiar(f.nombre, v)}><span className="font-semibold">{NOMBRES[f.nombre] ?? f.nombre}</span><span className="block text-niebla">{f.que_hace}</span></Interruptor></li>))}</ul>
    </div>
  )
}

type Fila = { proveedor: string; disponible: boolean; accion?: string; razon?: string; modelo?: string; ms?: number; usd?: number; tokens?: number; error?: string }
const MARCAS: Record<string, string> = { aula: 'Modo aula', openai: 'OpenAI', anthropic: 'Anthropic' }
function Comparar() {
  const [texto, setTexto] = useState('Me hace un ruido raro al girar'), [filas, setFilas] = useState<Fila[] | null>(null), [va, setVa] = useState(false), [fallo, setFallo] = useState<string | null>(null)
  const lanzar = async () => { setVa(true); setFallo(null); try { setFilas(await pedir('/maquinas/comparar', 'POST', { mensaje: texto })) } catch (e) { setFallo((e as Error).message) } setVa(false) }
  return (
    <div className="grid gap-8">
      <form className="grid gap-3 md:grid-cols-[1fr_auto] md:items-end" onSubmit={e => { e.preventDefault(); void lanzar() }}>
        <label className="grid gap-2"><span className="text-lg text-[#d5d8dd]">La misma frase para todos. ¿Qué paso elige cada uno y cuánto cuesta?</span><input className="campo bg-cuadro-2 text-lg shadow-[inset_0_0_0_1.5px_var(--color-niebla)] focus:shadow-[inset_0_0_0_2px_var(--color-senal)]" value={texto} onChange={e => setTexto(e.target.value)} maxLength={300} /></label>
        <button className="boton boton-senal" disabled={va || !texto.trim()}>{va ? 'Preguntando…' : 'Comparar'}</button>
      </form>
      {fallo && <p role="alert">{fallo}</p>}
      {filas && <ul>{filas.map(f => (
        <li key={f.proveedor} className="grid gap-x-8 gap-y-1 border-t border-cuadro-3 py-5 md:grid-cols-[12rem_1fr_auto]">
          <div><h3 className="font-semibold">{MARCAS[f.proveedor]}</h3>{f.modelo && f.modelo !== 'aula' && <p className="text-niebla">{f.modelo}</p>}</div>
          {f.accion ? <p><span className="font-semibold">{nombreAccion(f.accion)}</span><span className="block text-niebla">{f.razon}</span></p> : <p className="text-niebla">{f.error ? `Ha fallado, ${f.error}` : 'Falta su clave en el archivo .env'}</p>}
          {f.accion && <p className="cifras text-niebla md:text-right">{seg(f.ms ?? 0)}<span className="block">{f.usd ? `${f.tokens} tokens, ${f.usd.toFixed(5)} USD` : 'Sin coste'}</span></p>}
        </li>))}</ul>}
    </div>
  )
}

function Reiniciar({ listo }: { listo: () => void }) {
  const [seguro, setSeguro] = useState(false), [fallo, setFallo] = useState<string | null>(null)
  return (
    <section className="flex flex-wrap items-center gap-4 border-t border-cuadro-3 pt-8">
      <p className="mr-auto max-w-[56ch] text-niebla">{fallo ?? 'Borra conversaciones, devoluciones y métricas, y deja la demo como el primer día.'}</p>
      {seguro ? <><button className="boton boton-senal" onClick={() => pedir('/maquinas/reiniciar', 'POST').then(() => { setSeguro(false); listo() }).catch((e: Error) => setFallo(e.message))}>Sí, reiniciar</button><button className="boton boton-claro" onClick={() => setSeguro(false)}>Cancelar</button></>
        : <button className="boton boton-claro" onClick={() => setSeguro(true)}>Reiniciar la demo</button>}
    </section>
  )
}
