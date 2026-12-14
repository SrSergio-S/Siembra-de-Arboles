/**
 * Hook reutilizable para cargar datos de la API.
 *
 * Maneja los estados "cargando", "error" y "datos", y vuelve a cargar cada
 * vez que la pantalla recibe el foco (p. ej. al regresar de sembrar un árbol).
 *
 *   const { datos, cargando, error, recargar } = useCarga(() => servicios.catalogo.listarZonas());
 */
import { useFocusEffect } from '@react-navigation/native';
import { useCallback, useRef, useState } from 'react';

import { mensajeDeError } from '../utilidades/formato';

interface ResultadoCarga<T> {
  datos: T | null;
  cargando: boolean;
  error: string | null;
  recargar: () => Promise<void>;
}

export function useCarga<T>(cargar: () => Promise<T>): ResultadoCarga<T> {
  const [datos, setDatos] = useState<T | null>(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Se guarda la función en una referencia para no recargar en cada render.
  const cargarRef = useRef(cargar);
  cargarRef.current = cargar;

  const recargar = useCallback(async () => {
    setCargando(true);
    setError(null);
    try {
      setDatos(await cargarRef.current());
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setCargando(false);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      void recargar();
    }, [recargar]),
  );

  return { datos, cargando, error, recargar };
}
