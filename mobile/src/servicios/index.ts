/**
 * Punto único donde se crean los servicios (inyección de dependencias).
 * Todos comparten el mismo `ClienteHttp`, y por lo tanto el mismo token.
 *
 * Las pantallas importan desde aquí:  import { servicios } from '../servicios';
 */
import { AlmacenSesion } from '../almacenamiento/AlmacenSesion';
import { ClienteHttp } from '../api/ClienteHttp';
import { ArbolServicio } from './ArbolServicio';
import { AuthServicio } from './AuthServicio';
import { CatalogoServicio } from './CatalogoServicio';
import { JornadaServicio } from './JornadaServicio';

const http = new ClienteHttp();

export const servicios = {
  http,
  auth: new AuthServicio(http, new AlmacenSesion()),
  catalogo: new CatalogoServicio(http),
  arboles: new ArbolServicio(http),
  jornadas: new JornadaServicio(http),
} as const;
