import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, Outlet, ScrollRestoration, useLocation } from 'react-router'
import { useSesion } from './sesion'

const SITIOS = [['/tienda', 'Tienda'], ['/pregunta', 'Pregunta'], ['/mostrador', 'Mostrador'], ['/maquinas', 'Sala de máquinas']] as const

export function Marca() {
  return (
    <Link to="/" viewTransition className="rotulo flex items-center gap-2 text-lg" aria-label="Recambios Pepito, inicio">
      <svg viewBox="0 0 40 40" className="size-7" aria-hidden="true">
        <circle cx="20" cy="20" r="19" fill="currentColor" /><circle cx="20" cy="20" r="8" className="fill-(--fondo)" />
        {[0, 72, 144, 216, 288].map(a => <circle key={a} cx="20" cy="6.5" r="2.1" className="fill-(--fondo)" transform={`rotate(${a} 20 20)`} />)}
      </svg>
      Pepito
    </Link>
  )
}

export function Marco() {
  const { pathname } = useLocation()
  const { yo, entrar } = useSesion()
  const menu = useRef<HTMLDetailsElement>(null)
  const portada = pathname === '/', oscuro = pathname === '/maquinas'
  const fondo = portada ? '#ffc21a' : oscuro ? '#0e0f11' : '#ffffff'
  // Sobre la escena la cabecera es transparente, para no cortar la rueda.
  const [escena, setEscena] = useState(true)
  useEffect(() => {
    if (!portada) return
    const mirar = () => setEscena((document.querySelector('#contenido section')?.getBoundingClientRect().bottom ?? 0) > 64)
    mirar(); addEventListener('scroll', mirar, { passive: true })
    return () => removeEventListener('scroll', mirar)
  }, [portada])
  useEffect(() => {
    menu.current?.removeAttribute('open')
    document.querySelector('meta[name=theme-color]')?.setAttribute('content', fondo)
  }, [pathname, fondo])

  const persona = !pathname.startsWith('/mostrador') && !oscuro && yo?.cliente && (
    <label className="flex items-center gap-2 text-sm">
      <span className="sr-only">Entrar como</span>
      <select value={yo.cliente.nombre.toLowerCase()} onChange={e => void entrar(e.target.value as 'ana' | 'luis')}
        className="min-h-11 cursor-pointer rounded-lg bg-transparent px-2 font-semibold hover:bg-black/8">
        <option value="ana">Soy Ana</option><option value="luis">Soy Luis</option>
      </select>
    </label>
  )

  return (
    <div className={`flex min-h-dvh flex-col ${oscuro ? 'oscuro bg-cuadro text-white' : ''}`} style={{ '--fondo': fondo } as React.CSSProperties}>
      <a href="#contenido" className="sr-only z-50 bg-tinta p-3 text-white focus:not-sr-only focus:fixed">Saltar al contenido</a>
      <header className={`${portada ? 'fixed inset-x-0' : 'sticky'} top-0 z-30 ${portada && escena ? 'bg-linear-to-b from-senal from-55% to-transparent' : 'bg-(--fondo)'}`}>
        <div className="pagina flex h-16 items-center justify-between gap-4">
          <Marca />
          <nav className="hidden items-center gap-1 md:flex" aria-label="Principal">
            {SITIOS.map(([a, t]) => (
              <NavLink key={a} to={a} viewTransition className={({ isActive }) =>
                `rounded-lg px-3 py-2.5 text-[0.95rem] font-medium underline-offset-[6px] hover:underline ${isActive ? 'underline decoration-2' : ''}`}>{t}</NavLink>
            ))}
            {persona}
          </nav>
          <details ref={menu} className="relative md:hidden">
            <summary className="flex min-h-11 list-none items-center rounded-lg px-3 font-semibold [&::-webkit-details-marker]:hidden">Menú</summary>
            <nav aria-label="Principal" className={`aparece absolute right-0 top-12 grid w-64 gap-1 rounded-xl p-2 shadow-2xl ${oscuro ? 'bg-cuadro-2' : 'bg-white'}`}>
              {SITIOS.map(([a, t]) => <NavLink key={a} to={a} viewTransition className={({ isActive }) =>
                `rounded-lg px-3 py-3 text-lg font-semibold ${isActive ? oscuro ? 'bg-cuadro-3' : 'bg-chapa' : ''}`}>{t}</NavLink>)}
              {persona}
            </nav>
          </details>
        </div>
      </header>
      <main id="contenido" className="flex-1"><Outlet /></main>
      {!oscuro && pathname !== '/pregunta' && <Pie />}
      <ScrollRestoration getKey={l => l.pathname + l.key} />
    </div>
  )
}

function Pie() {
  return (
    <footer className="bg-tinta text-white" style={{ '--fondo': '#111113' } as React.CSSProperties}>
      <div className="pagina grid gap-8 py-12 md:grid-cols-[1fr_auto] md:items-end">
        <div className="grid gap-3">
          <Marca />
          <p className="max-w-[52ch] text-niebla">Tienda ficticia del Intensive Master Desarrollo Agéntico. Las piezas, los precios y las personas son inventados y no se vende nada.</p>
          <p className="text-niebla">Creada por <span className="text-white">José Manuel Cañadas Berga</span></p>
        </div>
        <p className="text-niebla">960 00 00 00, de lunes a viernes de 9 a 18 h</p>
      </div>
    </footer>
  )
}

export function SinPagina() {
  return (
    <div className="pagina grid min-h-[70dvh] content-center justify-items-start gap-5">
      <h1 className="rotulo text-4xl md:text-6xl">Esa pieza no la tenemos</h1>
      <p className="text-lg text-humo">La página que buscas no existe o ha cambiado de sitio.</p>
      <a href="/tienda" className="boton">Ir a la tienda</a>
    </div>
  )
}
