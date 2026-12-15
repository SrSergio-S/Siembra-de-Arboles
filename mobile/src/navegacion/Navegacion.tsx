/**
 * Navegación de la app.
 *  - Sin sesión: Login y Registro.
 *  - Con sesión: pestañas inferiores + pantallas de detalle.
 */
import { Ionicons } from '@expo/vector-icons';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { DefaultTheme, NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import type { ComponentProps } from 'react';

import { Cargando } from '../componentes/Basicos';
import { useSesion } from '../contexto/SesionContexto';
import { ArbolDetallePantalla } from '../pantallas/ArbolDetallePantalla';
import { ArbolesZonaPantalla } from '../pantallas/ArbolesZonaPantalla';
import { InicioPantalla } from '../pantallas/InicioPantalla';
import { JornadasPantalla } from '../pantallas/JornadasPantalla';
import { LoginPantalla } from '../pantallas/LoginPantalla';
import { NuevaJornadaPantalla } from '../pantallas/NuevaJornadaPantalla';
import { NuevaZonaPantalla } from '../pantallas/NuevaZonaPantalla';
import { PerfilPantalla } from '../pantallas/PerfilPantalla';
import { RegistroPantalla } from '../pantallas/RegistroPantalla';
import { SembrarPantalla } from '../pantallas/SembrarPantalla';
import { ZonasPantalla } from '../pantallas/ZonasPantalla';
import { colores } from '../tema/tema';
import type { PestanasParams, RaizParams } from './tipos';

const Pila = createNativeStackNavigator<RaizParams>();
const Pestanas = createBottomTabNavigator<PestanasParams>();

type NombreIcono = ComponentProps<typeof Ionicons>['name'];

const ICONOS: Record<keyof PestanasParams, NombreIcono> = {
  Inicio: 'stats-chart',
  Zonas: 'map',
  Sembrar: 'add-circle',
  Jornadas: 'calendar',
  Perfil: 'person',
};

const temaNavegacion = {
  ...DefaultTheme,
  colors: { ...DefaultTheme.colors, primary: colores.primario, background: colores.fondo },
};

const opcionesEncabezado = {
  headerStyle: { backgroundColor: colores.primario },
  headerTintColor: colores.blanco,
  headerTitleStyle: { fontWeight: '700' as const },
  headerBackButtonDisplayMode: 'minimal' as const, // Solo la flecha, sin texto.
};

function PestanasPrincipales() {
  return (
    <Pestanas.Navigator
      screenOptions={({ route }) => ({
        ...opcionesEncabezado,
        tabBarActiveTintColor: colores.primario,
        tabBarIcon: ({ color, size }) => (
          <Ionicons name={ICONOS[route.name]} color={color} size={size} />
        ),
      })}
    >
      <Pestanas.Screen name="Inicio" component={InicioPantalla} />
      <Pestanas.Screen name="Zonas" component={ZonasPantalla} />
      <Pestanas.Screen name="Sembrar" component={SembrarPantalla} options={{ title: 'Sembrar árbol', tabBarLabel: 'Sembrar' }} />
      <Pestanas.Screen name="Jornadas" component={JornadasPantalla} />
      <Pestanas.Screen name="Perfil" component={PerfilPantalla} />
    </Pestanas.Navigator>
  );
}

export function Navegacion() {
  const { usuario, restaurando } = useSesion();

  if (restaurando) return <Cargando />;

  return (
    <NavigationContainer theme={temaNavegacion}>
      <Pila.Navigator screenOptions={opcionesEncabezado}>
        {usuario ? (
          <>
            <Pila.Screen name="Pestanas" component={PestanasPrincipales} options={{ headerShown: false }} />
            <Pila.Screen
              name="ArbolesZona"
              component={ArbolesZonaPantalla}
              options={({ route }) => ({ title: route.params.nombre })}
            />
            <Pila.Screen name="ArbolDetalle" component={ArbolDetallePantalla} options={{ title: 'Detalle del árbol' }} />
            <Pila.Screen name="NuevaZona" component={NuevaZonaPantalla} options={{ title: 'Nueva zona' }} />
            <Pila.Screen name="NuevaJornada" component={NuevaJornadaPantalla} options={{ title: 'Nueva jornada' }} />
          </>
        ) : (
          <>
            <Pila.Screen name="Login" component={LoginPantalla} options={{ headerShown: false }} />
            <Pila.Screen name="Registro" component={RegistroPantalla} options={{ title: 'Crear cuenta' }} />
          </>
        )}
      </Pila.Navigator>
    </NavigationContainer>
  );
}
