/**
 * Clase que hace TODAS las peticiones a la API.
 * Envía el token de sesión y convierte los errores en mensajes en español.
 */
import { URL_API } from '../config/entorno';

const TIEMPO_ESPERA_MS = 10000;

/** Error con un mensaje listo para mostrar en pantalla. */
export class ErrorApi extends Error {
  estado: number; // Código HTTP (0 si no hubo conexión)

  constructor(mensaje: string, estado: number) {
    super(mensaje);
    this.estado = estado;
  }
}

export class ClienteHttp {
  private token: string | null = null;

  establecerToken(token: string | null) {
    this.token = token;
  }

  get<T>(ruta: string): Promise<T> {
    return this.enviar<T>('GET', ruta);
  }

  post<T>(ruta: string, datos: unknown): Promise<T> {
    return this.enviar<T>('POST', ruta, datos);
  }

  private async enviar<T>(metodo: string, ruta: string, datos?: unknown): Promise<T> {
    const cabeceras: Record<string, string> = { 'Content-Type': 'application/json' };
    if (this.token) {
      cabeceras.Authorization = `Bearer ${this.token}`;
    }

    // Si la API no responde en 10 segundos se cancela la petición.
    const controlador = new AbortController();
    const temporizador = setTimeout(() => controlador.abort(), TIEMPO_ESPERA_MS);

    let respuesta: Response;
    try {
      respuesta = await fetch(URL_API + ruta, {
        method: metodo,
        headers: cabeceras,
        body: datos === undefined ? undefined : JSON.stringify(datos),
        signal: controlador.signal,
      });
    } catch {
      throw new ErrorApi(
        'No se pudo conectar con la API. Revise que esté encendida y que el celular ' +
          'esté en la misma red Wi-Fi que el computador.',
        0,
      );
    } finally {
      clearTimeout(temporizador);
    }

    const texto = await respuesta.text();
    const json = texto ? JSON.parse(texto) : null;

    if (!respuesta.ok) {
      // La API siempre responde los errores como { "detalle": "mensaje" }
      throw new ErrorApi(json?.detalle ?? `Error ${respuesta.status}`, respuesta.status);
    }
    return json as T;
  }
}
