import { afterEach, expect, test, vi } from 'vitest'
import { escuchar, Fallo, pedir } from './api'
import { fotogramaEn } from './partes/secuencia'

afterEach(() => vi.unstubAllGlobals())

function responde(trozos: string[], estado = 200) {
  const cuerpo = new ReadableStream({
    start(c) { for (const t of trozos) c.enqueue(new TextEncoder().encode(t)); c.close() },
  })
  vi.stubGlobal('fetch', vi.fn(async () => new Response(cuerpo, { status: estado })))
}

test('un evento partido en dos trozos de red llega entero', async () => {
  responde(['data: {"tipo":"texto","te', 'xto":"Hola"}\n\ndata: {"tipo":"tex', 'to","texto":" Ana"}\n\n'])
  const textos: string[] = []
  for await (const e of escuchar('/charla', {})) if (e.tipo === 'texto') textos.push(e.texto)
  expect(textos).toEqual(['Hola', ' Ana'])
})

test('un acento partido por la mitad no se rompe', async () => {
  const b = new TextEncoder().encode('data: {"tipo":"texto","texto":"Batería"}\n\n'), corte = b.indexOf(0xc3) + 1
  vi.stubGlobal('fetch', vi.fn(async () => new Response(new ReadableStream({
    start(c) { c.enqueue(b.slice(0, corte)); c.enqueue(b.slice(corte)); c.close() },
  }))))
  for await (const e of escuchar('/charla', {})) if (e.tipo === 'texto') expect(e.texto).toBe('Batería')
})

test('un fallo de la API llega con su mensaje', async () => {
  responde(['{"detail":"Antes confirma o cancela la devolución."}'], 409)
  await expect(pedir('/charla')).rejects.toThrow(Fallo)
  responde(['{"detail":"Antes confirma o cancela la devolución."}'], 409)
  await expect(pedir('/charla')).rejects.toThrow('Antes confirma')
})

test('el scroll recorre los fotogramas sin saltos ni salirse', () => {
  const claves = [[0, 0], [0.5, 60], [1, 119]] as const
  expect(fotogramaEn(claves, 0)).toBe(0)
  expect(fotogramaEn(claves, 1)).toBe(119)
  const f = Array.from({ length: 101 }, (_, i) => fotogramaEn(claves, i / 100))
  expect(f.every((x, i) => !i || x >= f[i - 1]!)).toBe(true)
})
