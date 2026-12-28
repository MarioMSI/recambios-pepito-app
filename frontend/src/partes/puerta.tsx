import { useState, type ReactNode } from 'react'
import { useSesion } from '../sesion'

/** Mostrador y Sala de máquinas piden entrar como empleado. En la demo es un clic. */
export function Puerta({ children }: { children: ReactNode }) {
  const { yo, entrar, fallo } = useSesion(), [error, setError] = useState<string | null>(null)
  if (yo?.empleado) return children
  return (
    <div className="pagina grid min-h-[calc(100dvh-4rem)] content-center justify-items-start gap-5">
      <h1 className="rotulo text-[clamp(2rem,5vw,4.4rem)]">Solo para quien trabaja aquí</h1>
      <p className="max-w-[48ch] text-lg opacity-75">Es otra sesión distinta de la de la tienda. Puedes tener a Ana en una pestaña y el mostrador en otra.</p>
      {fallo || error ? <p role="alert">{fallo ?? error}</p> : <button className="boton in-[.oscuro]:boton-senal" disabled={!yo} onClick={() => entrar('pepito').catch((e: Error) => setError(e.message))}>Entrar como Pepito</button>}
    </div>
  )
}

export function Pestañas<T extends string>({ opciones, valor, cambiar, nombre }: { opciones: readonly (readonly [T, string, number?])[]; valor: T; cambiar: (v: T) => void; nombre: string }) {
  return (
    <div className="-mx-1 flex gap-1 overflow-x-auto px-1 [scrollbar-width:none]" role="tablist" aria-label={nombre}
      onKeyDown={e => {
        const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0
        if (!d) return
        const i = (opciones.findIndex(o => o[0] === valor) + d + opciones.length) % opciones.length
        cambiar(opciones[i]![0]); (e.currentTarget.children[i] as HTMLElement).focus()
      }}>
      {opciones.map(([id, t, n]) => (
        <button key={id} role="tab" id={`p-${id}`} aria-selected={valor === id} aria-controls="panel" tabIndex={valor === id ? 0 : -1} onClick={() => cambiar(id)}
          className={`flex min-h-12 shrink-0 items-center gap-2 border-b-3 px-3 text-lg font-semibold transition-colors ${valor === id ? 'border-current' : 'border-transparent opacity-65 hover:opacity-100'}`}>
          {t}{!!n && <span className="cifras rounded-full bg-senal px-2 text-sm leading-6 text-tinta">{n}</span>}
        </button>
      ))}
    </div>
  )
}
