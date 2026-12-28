import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import { pedir, type Yo } from './api'

type Quien = 'ana' | 'luis' | 'pepito'
type Contexto = {
  yo: Yo | null; coche: string; cambiarCoche: (c: string) => void; entrar: (q: Quien) => Promise<void>; fallo: string | null
}
const Sesion = createContext<Contexto | null>(null)

export function ConSesion({ children }: { children: ReactNode }) {
  const [yo, setYo] = useState<Yo | null>(null)
  const [coche, setCoche] = useState('')
  const [fallo, setFallo] = useState<string | null>(null)

  const entrar = useCallback(async (persona: Quien) => {
    const y = await pedir<Yo>('/sesion', 'POST', { persona })
    setYo(y)
    if (persona !== 'pepito') setCoche(y.cliente?.coche ?? '')
  }, [])

  useEffect(() => {
    // La demo abre con Ana dentro, para que se pueda probar sin pasar por ningún formulario.
    pedir<Yo>('/yo')
      .then(y => { setYo(y); return y.cliente ? setCoche(y.cliente.coche ?? '') : entrar('ana') })
      .catch((e: Error) => setFallo(e.message))
  }, [entrar])

  const valor = useMemo(() => ({ yo, coche, cambiarCoche: setCoche, entrar, fallo }), [yo, coche, entrar, fallo])
  return <Sesion value={valor}>{children}</Sesion>
}

export function useSesion(): Contexto {
  const c = useContext(Sesion)
  if (!c) throw new Error('Falta <ConSesion>')
  return c
}
