/** Registro, inicio y cierre de sesión. */
import type { AlmacenSesion } from '../almacenamiento/AlmacenSesion';
import { type ClienteHttp, ErrorApi } from '../api/ClienteHttp';
import type { Sesion, Usuario } from '../modelos/tipos';

export class AuthServicio {
  constructor(
    private readonly http: ClienteHttp,
    private readonly almacen: AlmacenSesion,
  ) {}

  async iniciarSesion(correo: string, contrasena: string): Promise<Usuario> {
    const sesion = await this.http.post<Sesion>('/auth/login', { correo, contrasena });
    return this.activar(sesion);
  }

  async registrar(nombre: string, correo: string, contrasena: string): Promise<Usuario> {
    const sesion = await this.http.post<Sesion>('/auth/registro', { nombre, correo, contrasena });
    return this.activar(sesion);
  }

  /**
   * Recupera la sesión guardada al abrir la app y confirma con la API que
   * siga siendo válida. Devuelve `null` si hay que iniciar sesión.
   */
  async restaurarSesion(): Promise<Usuario | null> {
    const guardada = await this.almacen.leer();
    if (!guardada) return null;

    this.http.establecerToken(guardada.token);
    try {
      return await this.http.get<Usuario>('/auth/yo');
    } catch (error) {
      if (error instanceof ErrorApi && error.esSesionInvalida) {
        await this.cerrarSesion();
        return null;
      }
      // Sin conexión: se conserva la sesión y se reintentará al usar la app.
      return guardada.usuario;
    }
  }

  async cerrarSesion(): Promise<void> {
    this.http.establecerToken(null);
    await this.almacen.borrar();
  }

  private async activar(sesion: Sesion): Promise<Usuario> {
    this.http.establecerToken(sesion.token);
    await this.almacen.guardar(sesion);
    return sesion.usuario;
  }
}
