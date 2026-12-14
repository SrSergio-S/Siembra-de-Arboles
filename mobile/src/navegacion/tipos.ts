/**
 * Tipos de las rutas: indican qué parámetros recibe cada pantalla.
 * TypeScript avisa si se navega a una pantalla con datos incorrectos.
 */
import type { BottomTabScreenProps } from '@react-navigation/bottom-tabs';
import type { CompositeScreenProps, NavigatorScreenParams } from '@react-navigation/native';
import type { NativeStackScreenProps } from '@react-navigation/native-stack';

export type PestanasParams = {
  Inicio: undefined;
  Zonas: undefined;
  Sembrar: { zonaId?: number } | undefined;
  Jornadas: undefined;
  Perfil: undefined;
};

export type RaizParams = {
  // Sin sesión
  Login: undefined;
  Registro: undefined;
  // Con sesión
  Pestanas: NavigatorScreenParams<PestanasParams>;
  ArbolesZona: { zonaId: number; nombre: string };
  ArbolDetalle: { arbolId: number };
  NuevaZona: undefined;
  NuevaJornada: undefined;
};

export type PropsRaiz<Ruta extends keyof RaizParams> = NativeStackScreenProps<RaizParams, Ruta>;

export type PropsPestana<Ruta extends keyof PestanasParams> = CompositeScreenProps<
  BottomTabScreenProps<PestanasParams, Ruta>,
  NativeStackScreenProps<RaizParams>
>;
