import { cleanup, render, screen } from '@testing-library/react'
import { createMemoryRouter } from 'react-router'
import { RouterProvider } from 'react-router/dom'
import { afterEach, expect, test, vi } from 'vitest'
import { Mostrador } from './paginas/mostrador'
import { Pregunta } from './paginas/pregunta'
import { ConSesion } from './sesion'

const ANA = { nombre: 'Ana', coche: 'Seat Ibiza 1.2 TSI 2015' }

function abrir(ruta: string, elemento: React.ReactNode, respuestas: Record<string, unknown>) {
  vi.stubGlobal('fetch', vi.fn(async (url: string) => Response.json(respuestas[url.replace('/api', '')] ?? [])))
  Element.prototype.scrollIntoView = () => undefined
  render(<ConSesion><RouterProvider router={createMemoryRouter([{ path: '*', element: elemento }], { initialEntries: [ruta] })} /></ConSesion>)
}
afterEach(() => { cleanup(); vi.unstubAllGlobals() })

test('con una devolución por confirmar no se puede escribir otra cosa', async () => {
  abrir('/pregunta', <Pregunta />, {
    '/yo': { cliente: ANA, empleado: null, proveedor: 'aula', entorno: 'local' },
    '/charla': {
      mensajes: [{ rol: 'cliente', texto: 'Quiero devolver las pastillas', momento: '2026-12-28T10:00:00' }], espera_mostrador: false,
      pendiente: { pedido: 'PP-1001', ref: 'PF-102', motivo: 'x', montada: false, embalaje_original: true, pieza: 'Pastillas Ferodo', importe: '29,90 €' },
    },
  })
  expect(await screen.findByText('¿Solicito esta devolución?')).toBeTruthy()
  expect((screen.getByLabelText('Tu mensaje') as HTMLInputElement).disabled).toBe(true)
})

test('un cliente no ve el mostrador', async () => {
  abrir('/mostrador', <Mostrador />, { '/yo': { cliente: ANA, empleado: null, proveedor: 'aula', entorno: 'local' } })
  expect(await screen.findByText('Solo para quien trabaja aquí')).toBeTruthy()
  expect(screen.queryByRole('tablist')).toBeNull()
})
