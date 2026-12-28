// Recorre la aplicación en Chrome real y guarda capturas. Falla si hay errores en consola o desplazamiento horizontal.
// node scripts/capturas.mjs <carpeta> [d|m] [portada,tienda,charla,maquinas]
// Necesita la API y la web arrancadas, y puppeteer-core (PUPPETEER indica dónde está). Reinicia los datos de la demo.
import fs from 'node:fs'
import { createRequire } from 'node:module'
const puppeteer = createRequire(import.meta.url)(process.env.PUPPETEER ?? 'puppeteer-core')
const [salida, v = 'd', partes = 'portada,tienda,charla,maquinas'] = process.argv.slice(2), web = process.env.WEB ?? 'http://127.0.0.1:5173'
fs.mkdirSync(salida, { recursive: true })
const chrome = process.env.CHROME ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe'
const b = await puppeteer.launch({ executablePath: chrome, headless: 'new', args: ['--hide-scrollbars', '--use-angle=d3d11', '--enable-gpu', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] })
const p = await b.newPage(), fallos = []
p.on('pageerror', e => fallos.push(e.message)); p.on('console', m => ['error', 'warning'].includes(m.type()) && fallos.push(m.text().slice(0, 200)))
p.on('response', r => r.status() >= 400 && fallos.push(`${r.status()} ${r.url()}`))
await p.setViewport(v === 'm' ? { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { width: 1440, height: 900 })
const espera = ms => new Promise(r => setTimeout(r, ms))
const foto = async n => {
  const ancho = await p.evaluate(w => document.documentElement.scrollWidth - w, v === 'm' ? 390 : 1440)
  if (ancho > 0) fallos.push(`${n} se sale ${ancho}px`)
  await p.screenshot({ path: `${salida}/${v}-${n}.jpg`, type: 'jpeg', quality: 86 })
}
const ir = async (ruta, ms = 1200) => { await p.goto(web + ruta, { waitUntil: 'load' }); await espera(ms) }
const pulsa = async (texto, ms = 900) => {
  const e = await p.evaluateHandle(t => [...document.querySelectorAll('button,a')].find(x => x.offsetParent && x.textContent.trim().startsWith(t)), texto)
  if (!e.asElement()) throw new Error(`No encuentro «${texto}»`)
  await e.asElement().click(); await espera(ms)
}
const hacer = {
  async portada() {
    await ir('/', 2500); await foto('01-portada')
    const alto = await p.evaluate(() => document.querySelector('section').offsetHeight - innerHeight)
    for (const [i, q] of [0.14, 0.26, 0.33, 0.45, 0.63, 0.8, 0.91, 1].entries()) { await p.evaluate(y => scrollTo(0, y), alto * q); await espera(1500); await foto(`0${i + 2}-rueda`) }
    for (const [i, q] of [0.35, 0.6, 0.86].entries()) { await p.evaluate(q => { const s = document.querySelectorAll('section')[1]; scrollTo(0, s.offsetTop + s.offsetHeight * q - innerHeight / 2) }, q); await espera(1000); await foto(`1${i}-recorrido`) }
    await p.evaluate(() => document.querySelectorAll('section')[2].scrollIntoView()); await espera(900); await foto('13-temario')
    await p.evaluate(() => scrollTo(0, 1e6)); await espera(900); await foto('14-pie')
  },
  async tienda() {
    await ir('/tienda'); await foto('20-tienda'); await p.evaluate(() => scrollTo(0, 900)); await espera(700); await foto('21-tienda-abajo')
    await ir('/tienda/BT-550'); await foto('22-ficha'); await p.evaluate(() => scrollTo(0, 1e6)); await espera(700); await foto('23-ficha-abajo')
    await ir('/no-existe', 500); await foto('24-sin-pagina')
  },
  async charla() {
    await ir('/', 300)
    await p.evaluate(async () => { await fetch('/api/sesion', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{"persona":"pepito"}' }); await fetch('/api/maquinas/reiniciar', { method: 'POST' }); await fetch('/api/sesion', { method: 'DELETE' }) })
    await ir('/pregunta'); await foto('30-charla'); await pulsa('Chirría al frenar', 2200); await foto('31-pieza')
    await p.type('#mensaje', 'Quiero devolver las pastillas PF-102'); await pulsa('Enviar', 2000)
    await p.type('#mensaje', 'No la he montado y tengo la caja'); await pulsa('Enviar', 2000); await foto('32-confirmar')
    await pulsa('Sí, solic', 2500); await foto('33-esperando')
    await ir('/mostrador'); if (await p.evaluate(() => document.body.innerText.includes('Entrar como Pepito'))) { await foto('40-puerta'); await pulsa('Entrar como Pepito', 1500) }
    await foto('41-devolucion'); await p.type('textarea', 'Tráela cuando quieras, de 9 a 18 h.'); await pulsa('Aprobar', 1500); await foto('42-resuelta')
    await ir('/pregunta', 1800); await foto('34-respuesta')
    await pulsa('Foto', 500); await p.click('[aria-label="Ejemplo, disco"]'); await espera(1800); await foto('35-foto')
    await ir('/mostrador'); await pulsa('Albarán', 500); await pulsa('Leer líneas', 900); await foto('43-albaran'); await pulsa('Quién hizo', 900); await foto('44-registro')
  },
  async maquinas() {
    await ir('/maquinas'); if (await p.evaluate(() => document.body.innerText.includes('Entrar como Pepito'))) await pulsa('Entrar como Pepito', 1500)
    await espera(2500); await foto('50-maquinas'); await p.evaluate(() => scrollTo(0, innerHeight * 0.95)); await espera(500); await foto('51-traza')
    await pulsa('Lanzar los seis', 3000); await p.evaluate(() => [...document.querySelectorAll('[role=tablist]')].at(-1).scrollIntoView()); await espera(500); await foto('52-ataques')
    await p.evaluate(() => document.querySelector('[role=switch]').click()); await pulsa('Lanzar los seis', 3500); await foto('53-sin-defensas')
    await pulsa('Averiar', 900); await foto('54-averias'); await pulsa('Comparar modelos', 500); await p.click('form button'); await espera(1500); await foto('55-comparar')
  },
}
try { for (const x of partes.split(',')) await hacer[x]() } catch (e) { fallos.push(e.message); await foto('99-fallo') }
await b.close()
console.log(v, partes, fallos.length ? [...new Set(fallos)] : 'sin fallos'); process.exitCode = fallos.length ? 1 : 0
