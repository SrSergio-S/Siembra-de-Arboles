/**
 * Configuración del entorno: dirección de la API.
 *
 * Con Expo Go, el celular descarga la app desde el computador donde corre
 * `npx expo start`. Esa misma máquina ejecuta la API de Python, así que se
 * toma su IP automáticamente (de `hostUri`) y se usa el puerto 8000.
 * Si la API está en otro lugar, defina EXPO_PUBLIC_API_URL en `mobile/.env`.
 */
import Constants from 'expo-constants';
import { Platform } from 'react-native';

const PUERTO_API = 8000;

/** Extrae la IP del servidor de desarrollo de Expo (ej. "192.168.1.5:8081"). */
function obtenerHostDesarrollo(): string | null {
  const hostUri = Constants.expoConfig?.hostUri;
  if (hostUri) {
    return hostUri.split(':')[0];
  }
  // En el navegador (modo web) se usa el mismo host de la página.
  if (Platform.OS === 'web' && typeof window !== 'undefined') {
    return window.location.hostname;
  }
  return null;
}

function resolverUrlApi(): string {
  const configurada = process.env.EXPO_PUBLIC_API_URL?.trim();
  if (configurada) {
    return configurada.replace(/\/+$/, ''); // Sin "/" final.
  }
  const host = obtenerHostDesarrollo() ?? 'localhost';
  return `http://${host}:${PUERTO_API}`;
}

export const URL_API = resolverUrlApi();

/** Tiempo máximo de espera de una petición antes de mostrar error. */
export const TIEMPO_ESPERA_MS = 10_000;
