/**
 * Guarda la sesión en el almacenamiento seguro del celular.
 *
 * En Android/iOS usa `expo-secure-store` (cifrado por el sistema). En el
 * navegador (modo web, solo para desarrollo) usa `localStorage`, porque
 * SecureStore no existe en la web.
 */
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

import type { Sesion } from '../modelos/tipos';

const CLAVE = 'siembra_sesion';

export class AlmacenSesion {
  async guardar(sesion: Sesion): Promise<void> {
    const valor = JSON.stringify(sesion);
    if (Platform.OS === 'web') {
      localStorage.setItem(CLAVE, valor);
    } else {
      await SecureStore.setItemAsync(CLAVE, valor);
    }
  }

  async leer(): Promise<Sesion | null> {
    const valor =
      Platform.OS === 'web' ? localStorage.getItem(CLAVE) : await SecureStore.getItemAsync(CLAVE);
    if (!valor) return null;
    try {
      return JSON.parse(valor) as Sesion;
    } catch {
      await this.borrar(); // Dato dañado: se descarta.
      return null;
    }
  }

  async borrar(): Promise<void> {
    if (Platform.OS === 'web') {
      localStorage.removeItem(CLAVE);
    } else {
      await SecureStore.deleteItemAsync(CLAVE);
    }
  }
}
