import { useCallback, useEffect, useState } from 'react'
import { pedir } from './api'

/** Pide una ruta y, si se le da un intervalo, la refresca mientras la pestaña está a la vista. */
export function useDatos<T>(ruta: string | null, cada = 0) {
  const [datos, setDatos] = useState<T | null>(null)
  const [fallo, setFallo] = useState<string | null>(null)
  const recargar = useCallback(async () => {
    if (!ruta) return
    try { setDatos(await pedir<T>(ruta)); setFallo(null) } catch (e) { setFallo((e as Error).message) }
  }, [ruta])
  useEffect(() => {
    void recargar()
    if (!cada) return
    const t = setInterval(() => { if (!document.hidden) void recargar() }, cada)
    return () => clearInterval(t)
  }, [recargar, cada])
  return { datos, fallo, recargar, setDatos }
}
