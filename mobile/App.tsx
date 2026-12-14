/**
 * Raíz de la aplicación: proveedores globales + navegación.
 */
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { ProveedorSesion } from './src/contexto/SesionContexto';
import { Navegacion } from './src/navegacion/Navegacion';

export default function App() {
  return (
    <SafeAreaProvider>
      <ProveedorSesion>
        <StatusBar style="light" />
        <Navegacion />
      </ProveedorSesion>
    </SafeAreaProvider>
  );
}
