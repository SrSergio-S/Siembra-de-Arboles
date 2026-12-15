/** Componentes pequeños de presentación usados en varias pantallas. */
import type { ReactNode } from 'react';
import {
  ActivityIndicator,
  Pressable,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from 'react-native';

import type { EstadoArbol } from '../modelos/tipos';
import { colores, ESTADOS, espacio, radio, texto } from '../tema/tema';

/** Contenedor con scroll, márgenes y "deslizar para recargar" opcional. */
export function Pantalla({
  children,
  onRecargar,
  recargando = false,
}: {
  children: ReactNode;
  onRecargar?: () => void;
  recargando?: boolean;
}) {
  return (
    <ScrollView
      style={estilos.pantalla}
      contentContainerStyle={estilos.contenido}
      keyboardShouldPersistTaps="handled"
      refreshControl={
        onRecargar ? <RefreshControl refreshing={recargando} onRefresh={onRecargar} /> : undefined
      }
    >
      {children}
    </ScrollView>
  );
}

/** Tarjeta blanca; si recibe `onPress` se puede tocar. */
export function Tarjeta({ children, onPress }: { children: ReactNode; onPress?: () => void }) {
  if (!onPress) return <View style={estilos.tarjeta}>{children}</View>;
  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      style={({ pressed }) => [estilos.tarjeta, pressed && { opacity: 0.8 }]}
    >
      {children}
    </Pressable>
  );
}

export function Titulo({ children }: { children: ReactNode }) {
  return <Text style={estilos.titulo}>{children}</Text>;
}

export function MensajeError({ mensaje }: { mensaje: string | null }) {
  if (!mensaje) return null;
  return (
    <View style={estilos.error} accessibilityRole="alert">
      <Text style={estilos.textoError}>{mensaje}</Text>
    </View>
  );
}

export function MensajeExito({ mensaje }: { mensaje: string | null }) {
  if (!mensaje) return null;
  return (
    <View style={estilos.exito} accessibilityRole="alert">
      <Text style={estilos.textoExito}>{mensaje}</Text>
    </View>
  );
}

export function Cargando() {
  return (
    <View style={estilos.centro}>
      <ActivityIndicator size="large" color={colores.primario} />
    </View>
  );
}

export function Vacio({ mensaje }: { mensaje: string }) {
  return <Text style={estilos.vacio}>{mensaje}</Text>;
}

/** Etiqueta de color con el estado del árbol. */
export function EtiquetaEstado({ estado }: { estado: EstadoArbol }) {
  const { etiqueta, color } = ESTADOS[estado];
  return (
    <View style={[estilos.etiquetaEstado, { backgroundColor: color }]}>
      <Text style={estilos.textoEstado}>{etiqueta}</Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { padding: espacio.m, paddingBottom: espacio.xl },
  tarjeta: {
    backgroundColor: colores.superficie,
    borderRadius: radio.m,
    padding: espacio.m,
    marginBottom: espacio.s + 4,
    borderWidth: 1,
    borderColor: colores.borde,
  },
  titulo: {
    fontSize: texto.subtitulo,
    fontWeight: '700',
    color: colores.texto,
    marginTop: espacio.s,
    marginBottom: espacio.s + 4,
  },
  error: {
    backgroundColor: colores.errorClaro,
    borderRadius: radio.s,
    padding: espacio.s + 4,
    marginBottom: espacio.m,
  },
  textoError: { color: colores.error, fontSize: texto.normal },
  exito: {
    backgroundColor: colores.primarioClaro,
    borderRadius: radio.s,
    padding: espacio.s + 4,
    marginBottom: espacio.m,
  },
  textoExito: { color: colores.primarioOscuro, fontSize: texto.normal, fontWeight: '600' },
  centro: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: espacio.xl },
  vacio: {
    color: colores.textoSecundario,
    textAlign: 'center',
    marginVertical: espacio.l,
    fontSize: texto.normal,
  },
  etiquetaEstado: {
    alignSelf: 'flex-start',
    borderRadius: radio.l,
    paddingHorizontal: espacio.s + 2,
    paddingVertical: 3,
  },
  textoEstado: { color: colores.blanco, fontSize: 12, fontWeight: '700' },
});
