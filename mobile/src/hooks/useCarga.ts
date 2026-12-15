/**
 * Hook para cargar datos de la API mostrando "cargando" y los errores.
 * Vuelve a cargar cada vez que se entra a la pantalla.
 *
 * Uso:  const { datos, cargando, error, recargar } = useCarga(() => servicios.catalogo.listarZonas());
 */
import { useFocusEffect } from '@react-navigation/native';
import { useCallback, useState } from 'react';

import { mensajeDeError } from '../utilidades/formato';

export function useCarga<T>(cargar: () => Promise<T>) {
  const [datos, setDatos] = useState<T | null>(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function recargar() {
    setCargando(true);
    setError(null);
    try {
      setDatos(await cargar());
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setCargando(false);
    }
  }

  // Se ejecuta cada vez que la pantalla aparece (también al volver a ella).
  useFocusEffect(
    useCallback(() => {
      recargar();
    }, []),
  );

  return { datos, cargando, error, recargar };
}
