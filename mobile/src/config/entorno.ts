/**
 * Dirección de la API de Python.
 *
 * Con Expo Go, la app se descarga desde el computador donde corre
 * "npx expo start", que es el mismo donde está encendida la API.
 * Por eso se toma la IP de ese computador y se usa el puerto 8000.
 */
import Constants from 'expo-constants';
import { Platform } from 'react-native';

// Si la detección automática falla, escriba aquí la IP del computador.
// Ejemplo: 'http://192.168.1.50:8000'
const URL_MANUAL = '';

function obtenerUrlApi(): string {
  if (URL_MANUAL) return URL_MANUAL;

  // hostUri tiene la forma "192.168.1.5:8081" (IP del computador : puerto de Expo)
  const hostUri = Constants.expoConfig?.hostUri;
  if (hostUri) return `http://${hostUri.split(':')[0]}:8000`;

  // En el navegador se usa el mismo computador de la página.
  if (Platform.OS === 'web') return `http://${window.location.hostname}:8000`;

  return 'http://localhost:8000';
}

export const URL_API = obtenerUrlApi();
