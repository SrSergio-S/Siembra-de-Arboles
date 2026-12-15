/** Obtiene la ubicación GPS del celular (pidiendo permiso la primera vez). */
import * as Location from 'expo-location';

export interface Coordenadas {
  latitud: number;
  longitud: number;
}

/** Redondea a 6 decimales (≈ 10 cm), la precisión que guarda MySQL. */
function redondear(valor: number): number {
  return Math.round(valor * 1e6) / 1e6;
}

export async function obtenerUbicacionActual(): Promise<Coordenadas> {
  const { status } = await Location.requestForegroundPermissionsAsync();
  if (status !== 'granted') {
    throw new Error('Debe permitir el acceso a la ubicación para registrar las coordenadas.');
  }
  const posicion = await Location.getCurrentPositionAsync({
    accuracy: Location.Accuracy.High,
  });
  return {
    latitud: redondear(posicion.coords.latitude),
    longitud: redondear(posicion.coords.longitude),
  };
}
