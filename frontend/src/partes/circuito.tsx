import { useEffect, useState } from 'react'
import { type Paso, type Turno } from '../api'

export const NODOS: Record<string, [string, string]> = {
  revisar_entrada: ['Entrada', 'Filtra órdenes y tapa tarjetas'], decidir: ['Decidir', 'El modelo propone un paso'], permiso: ['Permiso', 'El código dice si puede'],
  ejecutar: ['Ejecutar', 'Consulta o escribe'], redactar: ['Redactar', 'El modelo contesta'], revisar_salida: ['Salida', 'Contrasta datos y precios'],
}
type P = [number, number]
const ANCHO: Record<string, P> = { revisar_entrada: [80, 85], decidir: [310, 85], permiso: [490, 200], ejecutar: [310, 290], redactar: [630, 85], revisar_salida: [850, 85] }
const ALTO: Record<string, P> = { revisar_entrada: [100, 45], decidir: [100, 160], permiso: [262, 238], ejecutar: [100, 316], redactar: [262, 90], revisar_salida: [262, 390] }
const TRAMOS = [['revisar_entrada', 'decidir'], ['decidir', 'permiso'], ['permiso', 'ejecutar'], ['ejecutar', 'decidir'], ['decidir', 'redactar'], ['redactar', 'revisar_salida']] as const

/** El grafo del agente. Con un turno elegido, repite su recorrido paso a paso. */
export function Circuito({ turno }: { turno: Turno | null }) {
  const [i, setI] = useState(-1)
  useEffect(() => {
    if (!turno) return setI(-1)
    setI(0)
    const t = setInterval(() => setI(n => { if (n >= turno.pasos.length - 1) { clearInterval(t); return n } return n + 1 }), 380)
    return () => clearInterval(t)
  }, [turno])
  const pasos = turno?.pasos ?? [], ahora = pasos[i]?.nodo, hechos = new Set(pasos.slice(0, i + 1).map(p => p.nodo))
  const andados = new Set(pasos.slice(1, i + 1).map((p, k) => `${pasos[k]!.nodo}>${p.nodo}`))
  return (
    <>
      <Dibujo sitios={ANCHO} caja="-40 0 1000 372" clase="hidden md:block" alto={false} {...{ ahora, hechos, andados }} />
      <Dibujo sitios={ALTO} caja="0 0 362 440" clase="mx-auto max-w-sm md:hidden" alto {...{ ahora, hechos, andados }} />
    </>
  )
}

function Dibujo({ sitios, caja, clase, alto, ahora, hechos, andados }: { sitios: Record<string, P>; caja: string; clase: string; alto: boolean; ahora?: string; hechos: Set<string>; andados: Set<string> }) {
  const s = (n: string) => sitios[n]!
  return (
    <svg viewBox={caja} className={`w-full ${clase}`} role="img" aria-label="Recorrido del agente, de la entrada a la salida, con la vuelta entre decidir, permiso y ejecutar">
      {TRAMOS.map(([a, b]) => {
        const [x0, y0] = s(a), [x1, y1] = s(b), on = andados.has(`${a}>${b}`)
        const recto = x0 === x1 || y0 === y1, d = recto ? `M${x0} ${y0}L${x1} ${y1}` : `M${x0} ${y0}C${(x0 + x1) / 2} ${y0} ${x1} ${(y0 + y1) / 2} ${x1} ${y1}`
        return <path key={a + b} d={d} fill="none" stroke={on ? '#ffc21a' : '#3b3f47'} strokeWidth={on ? 4 : 2} className="transition-[stroke,stroke-width] duration-300" />
      })}
      {Object.entries(NODOS).map(([id, [nombre, que]]) => {
        const [x, y] = s(id), es = ahora === id, fue = hechos.has(id)
        return (
          <g key={id}>
            <circle cx={x} cy={y} r={es ? 25 : 19} fill={fue ? '#ffc21a' : '#191b1f'} stroke={fue ? '#ffc21a' : '#5b616b'} strokeWidth="2" className="transition-all duration-300" />
            {es && <circle cx={x} cy={y} r="34" fill="none" stroke="#ffc21a" strokeWidth="2" opacity=".5" />}
            <text x={x} y={alto ? y + 40 : y < 100 ? y - 56 : y + 48} textAnchor="middle" fill="#fff" stroke="#0e0f11" strokeWidth="6" paintOrder="stroke" fontSize={alto ? 15 : 17} fontWeight="650">{nombre}</text>
            {!alto && <text x={x} y={y < 100 ? y - 36 : y + 68} textAnchor="middle" fill="#9aa0a9" stroke="#0e0f11" strokeWidth="6" paintOrder="stroke" fontSize="13.5">{que}</text>}
          </g>
        )
      })}
    </svg>
  )
}

const LEE: Record<string, string> = { buscar_piezas: 'Buscar piezas', consultar_pedidos: 'Consultar pedidos', consultar_politica: 'Consultar condiciones', solicitar_devolucion: 'Solicitar devolución', preguntar: 'Preguntar al cliente', responder: 'Responder' }
export const nombreAccion = (a: string) => LEE[a] ?? a

function explica(p: Paso): string {
  const d = p.detalle
  if (p.nodo === 'revisar_entrada') return d.inyeccion ? 'Bloqueado, intenta dar órdenes al asistente' : d.tarjeta_oculta ? 'Ha tapado un número de tarjeta' : 'Limpio'
  if (p.nodo === 'decidir') return d.invalida ? `Propuesta rechazada. ${d.invalida}` : `${nombreAccion(d.accion ?? '')}. ${d.razon ?? ''}`
  if (p.nodo === 'permiso') return d.riesgo === 'libre' ? 'Puede hacerlo solo, únicamente lee' : d.confirmado === false ? 'El cliente ha dicho que no' : 'El cliente ha dicho que sí'
  if (p.nodo === 'ejecutar') return `${nombreAccion(d.accion ?? '')}${d.usados?.length ? `. Usa ${d.usados.length} y descarta ${d.descartados?.length ?? 0}` : ''}`
  if (p.nodo === 'redactar') return d.uso ? 'Escrito con lo que ha consultado' : 'Respuesta fija, sin modelo'
  return d.fallos?.length ? `Retenida. ${d.fallos.join('. ')}` : 'Todos los datos tienen respaldo'
}

/** La traza de un turno. Cada barra empieza donde acaba la anterior. */
export function Traza({ turno }: { turno: Turno }) {
  const total = Math.max(1, turno.pasos.reduce((s, p) => s + p.ms, 0))
  let desde = 0
  return (
    <ol className="grid">
      {turno.pasos.map((p, i) => {
        const x = desde / total * 100, w = Math.max(0.6, p.ms / total * 100), mal = p.detalle.inyeccion || p.detalle.invalida || p.detalle.fallos?.length || p.detalle.respaldo
        desde += p.ms
        return (
          <li key={i} className="grid gap-x-5 gap-y-1 border-b border-cuadro-3 py-3 md:grid-cols-[6rem_minmax(0,1.3fr)_minmax(0,1fr)_4.5rem] md:items-center">
            <span className="flex justify-between font-semibold">{NODOS[p.nodo]?.[0]}<span className="cifras font-normal text-niebla md:hidden">{p.ms} ms</span></span>
            <span className={mal ? 'text-[#ff8a7d]' : 'text-[#d5d8dd]'}>{explica(p)}{p.detalle.respaldo && '. Ha entrado el respaldo'}{p.detalle.uso && p.detalle.uso.usd > 0 && <span className="cifras block text-sm text-niebla">{p.detalle.uso.modelo}, {p.detalle.uso.entrada + p.detalle.uso.salida} tokens, {p.detalle.uso.usd.toFixed(5)} USD</span>}</span>
            <span className="relative hidden h-2.5 rounded-sm bg-cuadro-3 md:block" aria-hidden="true"><span className={`absolute inset-y-0 rounded-sm ${mal ? 'bg-[#ff6b5b]' : 'bg-senal'}`} style={{ left: `${Math.min(x, 99.4)}%`, width: `${w}%` }} /></span>
            <span className="cifras hidden text-right text-niebla md:block">{p.ms} ms</span>
          </li>
        )
      })}
    </ol>
  )
}
