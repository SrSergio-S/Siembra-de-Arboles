/**
 * Aquí se crean los servicios una sola vez. Todos comparten el mismo
 * ClienteHttp, así el token de sesión es el mismo para todos.
 *
 * Uso en las pantallas:  import { servicios } from '../servicios';
 */
import { AlmacenSesion } from '../almacenamiento/AlmacenSesion';
import { ClienteHttp } from '../api/ClienteHttp';
import { ArbolServicio } from './ArbolServicio';
import { AuthServicio } from './AuthServicio';
import { CatalogoServicio } from './CatalogoServicio';
import { JornadaServicio } from './JornadaServicio';

const http = new ClienteHttp();

export const servicios = {
  auth: new AuthServicio(http, new AlmacenSesion()),
  catalogo: new CatalogoServicio(http),
  arboles: new ArbolServicio(http),
  jornadas: new JornadaServicio(http),
};
