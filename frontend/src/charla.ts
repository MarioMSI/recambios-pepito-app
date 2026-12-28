import { useCallback, useEffect, useRef, useState } from 'react'
import { escuchar, Fallo, pedir, type Charla, type Documento, type Mensaje, type Pendiente } from './api'

/** Lo que el asistente cuenta que está haciendo, en palabras de cliente. */
const HACIENDO: Record<string, string> = {
  revisar_entrada: 'Leo tu mensaje', decidir: 'Pienso qué hacer', permiso: 'Miro si puedo hacerlo', ejecutar: 'Busco en la tienda',
  redactar: 'Te escribo', revisar_salida: 'Compruebo los datos',
}
export type Visto = { razon: string; usados: Documento[]; descartados: Documento[]; respaldo: boolean }

export function useCharla(activa: boolean) {
  const [mensajes, setMensajes] = useState<Mensaje[] | null>(null)
  const [pendiente, setPendiente] = useState<Pendiente | null>(null)
  const [espera, setEspera] = useState(false)
  const [vivo, setVivo] = useState<string | null>(null)
  const [haciendo, setHaciendo] = useState<string | null>(null)
  const [visto, setVisto] = useState<Visto | null>(null)
  const [fallo, setFallo] = useState<string | null>(null)
  const ocupado = useRef(false)

  const cargar = useCallback(async () => {
    const c = await pedir<Charla>('/charla')
    if (ocupado.current) return
    setMensajes(c.mensajes); setPendiente(c.pendiente); setEspera(c.espera_mostrador)
  }, [])

  useEffect(() => { if (activa) cargar().catch((e: Error) => { setMensajes([]); setFallo(e.message) }) }, [activa, cargar])
  // Mientras el mostrador tiene algo por contestar, se pregunta cada pocos segundos.
  useEffect(() => {
    if (!espera) return
    const t = setInterval(() => { if (!document.hidden) cargar().catch(() => undefined) }, 3000)
    return () => clearInterval(t)
  }, [espera, cargar])

  const turno = useCallback(async (ruta: string, cuerpo: unknown, mio: string) => {
    if (ocupado.current) return
    ocupado.current = true
    setFallo(null); setVivo(''); setPendiente(null); setHaciendo('Leo tu mensaje')
    setMensajes(m => [...m ?? [], { rol: 'cliente', texto: mio, momento: new Date().toISOString().slice(0, 23) }])
    const nuevo: Visto = { razon: '', usados: [], descartados: [], respaldo: false }
    try {
      for await (const e of escuchar(ruta, cuerpo)) {
        if (e.tipo === 'paso') {
          if (e.estado === 'entra') setHaciendo(HACIENDO[e.nodo] ?? null)
          else {
            if (e.nodo === 'decidir' && !nuevo.razon) nuevo.razon = e.detalle?.razon ?? ''
            nuevo.usados.push(...e.detalle?.usados ?? []); nuevo.descartados.push(...e.detalle?.descartados ?? [])
            nuevo.respaldo ||= !!e.detalle?.respaldo
            setVisto({ ...nuevo })
          }
        } else if (e.tipo === 'texto') setVivo(v => (v ?? '') + e.texto)
        else if (e.tipo === 'borrar') setVivo('')
        else if (e.tipo === 'mensaje') { setMensajes(m => [...m ?? [], e.mensaje]); setVivo(null) }
        else if (e.tipo === 'confirmar') setPendiente(e.datos)
        else if (e.tipo === 'error') setFallo(e.texto)
      }
    } catch (e) { setFallo(e instanceof Fallo ? e.message : 'Se ha cortado la conexión. Prueba otra vez.') }
    ocupado.current = false
    setVivo(null); setHaciendo(null)
    cargar().catch(() => undefined)
  }, [cargar])

  return {
    mensajes, pendiente, espera, vivo, haciendo, visto, fallo, setFallo,
    enviar: useCallback((t: string) => turno('/charla', { mensaje: t }, t), [turno]),
    confirmar: (si: boolean) => turno('/charla/confirmar', { si }, si ? 'Sí, solicítala' : 'No, déjalo'),
    nueva: async () => { await pedir('/charla', 'DELETE'); setMensajes([]); setPendiente(null); setVisto(null); setEspera(false); setFallo(null) },
  }
}
