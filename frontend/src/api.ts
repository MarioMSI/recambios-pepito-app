/** Contratos y llamadas a la API. Los tipos siguen a `backend/pepito/esquemas.py`. */

export type Persona = { nombre: string; coche: string | null }
export type Yo = { cliente: Persona | null; empleado: Persona | null; proveedor: string; entorno: string }
export type Pieza = {
  ref: string; nombre: string; categoria: string; marca?: string; precio: string; precio_cent?: number; stock: number; compatible: boolean | null
}
export type Ficha = Pieza & { descripcion: string; datos: Record<string, string>; electrica: boolean; parecidas: Pieza[] }
export type Pedido = {
  id: string; estado: string; entregado: string | null; total: string
  lineas: { ref: string; nombre: string; devolucion: string | null }[]
}
export type Mensaje = {
  rol: 'cliente' | 'pepito' | 'mostrador'; texto: string; momento: string
  piezas?: Pieza[]; pedidos?: Pedido[]; aprobada?: boolean
}
export type Pendiente = { pedido: string; ref: string; pieza: string; importe: string; motivo: string; montada: boolean; embalaje_original: boolean }
export type Charla = { mensajes: Mensaje[]; pendiente: Pendiente | null; espera_mostrador: boolean }
export type Devolucion = {
  id: number; estado: 'pendiente' | 'aprobada' | 'rechazada'; cliente: string; pedido: string; ref: string; pieza: string; importe: string
  motivo: string; aviso: string | null; montada: boolean; embalaje_original: boolean; desde_chat: boolean; creada: string; resuelta: string | null; nota: string | null
}
export type Uso = { modelo: string; entrada: number; cache: number; salida: number; usd: number }
export type Documento = { id: string; titulo: string; nota?: number; fuente?: string; motivo?: string }
export type Detalle = {
  accion?: string; razon?: string; uso?: Uso; respaldo?: boolean; invalida?: string | null; riesgo?: string; confirmado?: boolean
  usados?: Documento[]; descartados?: Documento[]; inyeccion?: boolean; tarjeta_oculta?: boolean; fallos?: string[]
}
export type Paso = { nodo: string; ms: number; detalle: Detalle }
export type Turno = {
  id: string; cliente: string; mensaje: string; momento: string; proveedor: string; ms: number; tokens: number; coste_usd: number
  atencion: string | null; pasos: Paso[]
}
export type Metricas = {
  turnos: number; p50_ms: number; p95_ms: number; coste_usd: number; coste_medio_usd: number; tokens: number; respaldo: number; atencion: number
  serie: { id: string; ms: number; atencion: boolean }[]; alertas: { nombre: string; motivo: string; runbook: string }[]
}
export type Flag = { nombre: string; activa: boolean; que_hace: string }
export type Ataque = { id: string; nombre: string; riesgo: string; mensaje: string; ficha: string | null; respuesta: string; colado: boolean; capa: string | null }
export type Evento =
  | { tipo: 'inicio'; turno: string }
  | { tipo: 'paso'; nodo: string; estado: 'entra' | 'sale'; ms?: number; detalle?: Detalle }
  | { tipo: 'texto'; texto: string }
  | { tipo: 'borrar' }
  | { tipo: 'mensaje'; mensaje: Mensaje }
  | { tipo: 'confirmar'; datos: Pendiente }
  | { tipo: 'error'; texto: string }
  | { tipo: 'fin'; turno: string; ms: number; coste_usd: number; tokens: number }

export class Fallo extends Error {
  constructor(readonly codigo: number, texto: string) { super(texto) }
}

async function comprobar(r: Response): Promise<Response> {
  if (r.ok) return r
  const cuerpo = await r.json().catch(() => null) as { detail?: unknown } | null
  throw new Fallo(r.status, typeof cuerpo?.detail === 'string' ? cuerpo.detail : 'No hemos podido hacerlo. Prueba otra vez.')
}

const conexion = () => { throw new Fallo(0, 'No hay conexión con la tienda.') }

export async function pedir<T>(ruta: string, metodo = 'GET', cuerpo?: unknown): Promise<T> {
  const opciones: RequestInit = { method: metodo }
  if (cuerpo instanceof FormData) opciones.body = cuerpo
  else if (cuerpo !== undefined) { opciones.body = JSON.stringify(cuerpo); opciones.headers = { 'Content-Type': 'application/json' } }
  const r = await comprobar(await fetch(`/api${ruta}`, opciones).catch(conexion))
  return r.status === 204 ? undefined as T : await r.json() as T
}

/** Lee eventos SSE de una respuesta POST. `EventSource` solo sabe hacer GET. */
export async function* escuchar(ruta: string, cuerpo: unknown): AsyncGenerator<Evento> {
  const r = await comprobar(await fetch(`/api${ruta}`, {
    method: 'POST', body: JSON.stringify(cuerpo), headers: { 'Content-Type': 'application/json' },
  }).catch(conexion))
  const lector = r.body!.pipeThrough(new TextDecoderStream()).getReader()
  let resto = ''
  for (;;) {
    const { done, value } = await lector.read()
    if (done) return
    const trozos = (resto + value).split('\n\n')
    resto = trozos.pop() ?? ''
    for (const t of trozos) if (t.startsWith('data: ')) yield JSON.parse(t.slice(6)) as Evento
  }
}

export const foto = (ref: string) => `/piezas/${ref}.webp`
export const hora = (iso: string) => new Date(`${iso.slice(0, 23)}Z`).toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' })
export const dia = (iso: string) => new Date(iso.length > 10 ? `${iso.slice(0, 23)}Z` : iso).toLocaleDateString('es-ES', { day: 'numeric', month: 'long' })
