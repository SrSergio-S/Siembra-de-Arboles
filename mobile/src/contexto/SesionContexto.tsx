/**
 * Contexto global de la sesión: quién es el usuario y las acciones para
 * entrar y salir. Cualquier pantalla lo usa con `useSesion()`.
 */
import { createContext, type ReactNode, useCallback, useContext, useEffect, useMemo, useState } from 'react';

import type { Usuario } from '../modelos/tipos';
import { servicios } from '../servicios';

interface ValorSesion {
  usuario: Usuario | null;
  /** `true` mientras se revisa si había una sesión guardada. */
  restaurando: boolean;
  esAdmin: boolean;
  iniciarSesion: (correo: string, contrasena: string) => Promise<void>;
  registrar: (nombre: string, correo: string, contrasena: string) => Promise<void>;
  cerrarSesion: () => Promise<void>;
}

const SesionContexto = createContext<ValorSesion | null>(null);

export function ProveedorSesion({ children }: { children: ReactNode }) {
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [restaurando, setRestaurando] = useState(true);

  const cerrarSesion = useCallback(async () => {
    await servicios.auth.cerrarSesion();
    setUsuario(null);
  }, []);

  // Al abrir la app: recuperar sesión y escuchar tokens vencidos.
  useEffect(() => {
    servicios.http.alRecibirNoAutorizado(() => void cerrarSesion());
    servicios.auth
      .restaurarSesion()
      .then(setUsuario)
      .finally(() => setRestaurando(false));
    return () => servicios.http.alRecibirNoAutorizado(null);
  }, [cerrarSesion]);

  const valor = useMemo<ValorSesion>(
    () => ({
      usuario,
      restaurando,
      esAdmin: usuario?.rol === 'admin',
      iniciarSesion: async (correo, contrasena) =>
        setUsuario(await servicios.auth.iniciarSesion(correo, contrasena)),
      registrar: async (nombre, correo, contrasena) =>
        setUsuario(await servicios.auth.registrar(nombre, correo, contrasena)),
      cerrarSesion,
    }),
    [usuario, restaurando, cerrarSesion],
  );

  return <SesionContexto.Provider value={valor}>{children}</SesionContexto.Provider>;
}

export function useSesion(): ValorSesion {
  const valor = useContext(SesionContexto);
  if (!valor) {
    throw new Error('useSesion debe usarse dentro de <ProveedorSesion>.');
  }
  return valor;
}
