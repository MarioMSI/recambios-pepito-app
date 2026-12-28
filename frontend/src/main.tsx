import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter } from 'react-router'
import { RouterProvider } from 'react-router/dom'
import './estilos.css'
import { Marco, SinPagina } from './marco'
import { Portada } from './paginas/portada'
import { ConSesion } from './sesion'

const rutas = createBrowserRouter([{
  element: <Marco />,
  errorElement: <SinPagina />,
  children: [
    { index: true, element: <Portada /> },
    { path: 'tienda', lazy: async () => ({ Component: (await import('./paginas/tienda')).Tienda }) },
    { path: 'tienda/:ref', lazy: async () => ({ Component: (await import('./paginas/ficha')).PaginaFicha }) },
    { path: 'pregunta', lazy: async () => ({ Component: (await import('./paginas/pregunta')).Pregunta }) },
    { path: 'mostrador', lazy: async () => ({ Component: (await import('./paginas/mostrador')).Mostrador }) },
    { path: 'maquinas', lazy: async () => ({ Component: (await import('./paginas/maquinas')).Maquinas }) },
    { path: '*', element: <SinPagina /> },
  ],
}])

createRoot(document.getElementById('raiz')!).render(
  <StrictMode><ConSesion><RouterProvider router={rutas} /></ConSesion></StrictMode>,
)
