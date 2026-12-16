/**
 * Guarda quién inició sesión para que cualquier pantalla lo sepa.
 * Las pantallas lo usan con:  const { usuario } = useSesion();
 */
import { createContext, ReactNode, useContext, useEffect, useState } from 'react';

import { Usuario } from '../modelos/tipos';
import { servicios } from '../servicios';

interface DatosSesion {
  usuario: Usuario | null;
  cargando: boolean; // true mientras se revisa si había una sesión guardada
  esAdmin: boolean;
  iniciarSesion: (correo: string, contrasena: string) => Promise<void>;
  registrar: (nombre: string, correo: string, contrasena: string) => Promise<void>;
  cerrarSesion: () => Promise<void>;
}

const SesionContexto = createContext<DatosSesion | null>(null);

export function ProveedorSesion({ children }: { children: ReactNode }) {
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [cargando, setCargando] = useState(true);

  // Al abrir la app se intenta recuperar la sesión anterior.
  useEffect(() => {
    servicios.auth
      .restaurarSesion()
      .then(setUsuario)
      .finally(() => setCargando(false));
  }, []);

  async function iniciarSesion(correo: string, contrasena: string) {
    setUsuario(await servicios.auth.iniciarSesion(correo, contrasena));
  }

  async function registrar(nombre: string, correo: string, contrasena: string) {
    setUsuario(await servicios.auth.registrar(nombre, correo, contrasena));
  }

  async function cerrarSesion() {
    await servicios.auth.cerrarSesion();
    setUsuario(null);
  }

  const datos: DatosSesion = {
    usuario,
    cargando,
    esAdmin: usuario?.rol === 'admin',
    iniciarSesion,
    registrar,
    cerrarSesion,
  };

  return <SesionContexto.Provider value={datos}>{children}</SesionContexto.Provider>;
}

export function useSesion(): DatosSesion {
  const datos = useContext(SesionContexto);
  if (!datos) {
    throw new Error('useSesion debe usarse dentro de ProveedorSesion');
  }
  return datos;
}
