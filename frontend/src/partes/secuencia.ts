/** Secuencia de fotogramas con transparencia sobre un canvas, atada al scroll. */

export const lim = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x))
export const paso = (a: number, b: number, x: number) => { x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x) }
/** Va a juego con la variante `alto` de Tailwind que usa la portada. */
export const VERTICAL = '(max-width:759px),(max-aspect-ratio:4/5)'

/** Claves [avance, fotograma]. Entre dos claves entra y sale suave. */
export function fotogramaEn(claves: readonly (readonly [number, number])[], p: number): number {
  for (let i = 1; i < claves.length; i++) {
    const [p0, f0] = claves[i - 1]!, [p1, f1] = claves[i]!
    if (p <= p1) return f0 + (f1 - f0) * paso(p0, p1, p)
  }
  return claves.at(-1)![1]
}

/** Primero carga uno de cada dieciséis fotogramas. El resto llega con `sigue()`, cuando ya se está bajando. */
export class Secuencia {
  private g: CanvasRenderingContext2D
  private im: (HTMLImageElement | undefined)[]
  private f = 0
  private dibujado = -1
  private viva = true
  private tope: number
  private hilos = 0
  private k = 0
  private orden: number[]
  /** Desplazamiento vertical en píxeles de pantalla. Aparta la rueda del texto en el móvil. */
  subir = 0

  constructor(private cv: HTMLCanvasElement, private ruta: string, readonly n: number, private lista: () => void) {
    this.g = cv.getContext('2d')!
    this.im = Array(n)
    this.orden = [...new Set([0, n - 1, ...[16, 8, 4, 2, 1].flatMap(s => Array.from({ length: Math.ceil(n / s) }, (_, i) => i * s))])]
    this.tope = Math.ceil(n / 16) + 1
    for (let j = 0; j < 6; j++) this.siguiente()
    this.talla()
    addEventListener('resize', this.talla)
  }

  private siguiente = () => {
    if (!this.viva || this.k >= Math.min(this.tope, this.n)) return
    this.hilos++
    const i = this.orden[this.k++]!, m = new Image()
    const sigue = () => { this.hilos--; this.siguiente() }
    m.decoding = 'async'
    m.onload = () => { if (!this.viva) return; this.im[i] = m; this.dibujado = -1; this.pinta(); if (i === 0) this.lista(); sigue() }
    m.onerror = sigue
    m.src = `${this.ruta}${String(i).padStart(3, '0')}.webp`
  }

  private talla = () => {
    const r = Math.min(devicePixelRatio || 1, 1.75), c = this.cv
    c.width = Math.round(c.clientWidth * r); c.height = Math.round(c.clientHeight * r)
    this.dibujado = -1; this.pinta()
  }

  sigue() { if (this.tope === this.n) return; this.tope = this.n; for (let j = this.hilos; j < 6; j++) this.siguiente() }
  ir(f: number, subir = 0) {
    if (Math.abs(subir - this.subir) > 0.5) { this.subir = subir; this.dibujado = -1 }
    this.f = lim(f, 0, this.n - 1); this.pinta()
  }

  private pinta() {
    const q = Math.round(this.f)
    let i = -1
    for (let d = 0; d < this.n; d++) { if (this.im[q - d]) { i = q - d; break } if (this.im[q + d]) { i = q + d; break } }
    if (i < 0 || !this.cv.width || i === this.dibujado) return
    this.dibujado = i
    const { cv, g } = this, m = this.im[i]!, W = cv.width, H = cv.height, s = Math.max(W / m.width, H / m.height), w = m.width * s, h = m.height * s
    g.clearRect(0, 0, W, H)
    g.imageSmoothingQuality = 'high'
    g.drawImage(m, (W - w) / 2, (H - h) / 2 - this.subir * (H / (cv.clientHeight || H)), w, h)
  }

  fin() { this.viva = false; removeEventListener('resize', this.talla) }
}
