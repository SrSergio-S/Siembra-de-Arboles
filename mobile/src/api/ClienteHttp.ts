/**
 * Cliente HTTP que centraliza TODA la comunicación con la API de Python.
 *
 * Responsabilidades:
 *  - Armar la URL completa y enviar/recibir JSON.
 *  - Adjuntar el token de sesión (`Authorization: Bearer ...`).
 *  - Cortar peticiones que tardan demasiado.
 *  - Convertir cualquier fallo en un `ErrorApi` con mensaje en español.
 */
import { TIEMPO_ESPERA_MS, URL_API } from '../config/entorno';

/** Error con un mensaje listo para mostrarse al usuario. */
export class ErrorApi extends Error {
  constructor(
    mensaje: string,
    /** Código HTTP; 0 si no hubo respuesta (sin conexión). */
    public readonly estado: number,
  ) {
    super(mensaje);
    this.name = 'ErrorApi';
  }

  get esSesionInvalida(): boolean {
    return this.estado === 401;
  }
}

type MetodoHttp = 'GET' | 'POST' | 'PUT' | 'DELETE';

export class ClienteHttp {
  private token: string | null = null;
  private alSesionInvalida: (() => void) | null = null;

  constructor(private readonly urlBase: string = URL_API) {}

  /** Guarda (o borra con `null`) el token que se envía en cada petición. */
  establecerToken(token: string | null): void {
    this.token = token;
  }

  /** Función a ejecutar cuando la API responde 401 (sesión vencida). */
  alRecibirNoAutorizado(callback: (() => void) | null): void {
    this.alSesionInvalida = callback;
  }

  get<T>(ruta: string): Promise<T> {
    return this.solicitar<T>('GET', ruta);
  }

  post<T>(ruta: string, cuerpo: unknown): Promise<T> {
    return this.solicitar<T>('POST', ruta, cuerpo);
  }

  private async solicitar<T>(metodo: MetodoHttp, ruta: string, cuerpo?: unknown): Promise<T> {
    const controlador = new AbortController();
    const temporizador = setTimeout(() => controlador.abort(), TIEMPO_ESPERA_MS);

    let respuesta: Response;
    try {
      respuesta = await fetch(`${this.urlBase}${ruta}`, {
        method: metodo,
        headers: this.armarCabeceras(),
        body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo),
        signal: controlador.signal,
      });
    } catch {
      throw new ErrorApi(
        `No se pudo conectar con la API (${this.urlBase}). Verifique que esté encendida ` +
          'y que el celular esté en la misma red Wi-Fi que el computador.',
        0,
      );
    } finally {
      clearTimeout(temporizador);
    }

    const datos = await this.leerJson(respuesta);
    if (!respuesta.ok) {
      if (respuesta.status === 401 && this.token) {
        this.alSesionInvalida?.();
      }
      const detalle = (datos as { detalle?: string } | null)?.detalle;
      throw new ErrorApi(detalle ?? `Error ${respuesta.status} del servidor.`, respuesta.status);
    }
    return datos as T;
  }

  private armarCabeceras(): Record<string, string> {
    const cabeceras: Record<string, string> = {
      'Content-Type': 'application/json',
      Accept: 'application/json',
    };
    if (this.token) {
      cabeceras.Authorization = `Bearer ${this.token}`;
    }
    return cabeceras;
  }

  /** Lee el cuerpo como JSON; devuelve `null` si viene vacío o no es JSON. */
  private async leerJson(respuesta: Response): Promise<unknown> {
    const texto = await respuesta.text();
    if (!texto) return null;
    try {
      return JSON.parse(texto);
    } catch {
      return null;
    }
  }
}
