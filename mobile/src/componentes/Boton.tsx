/** Botón principal de la app, con estado de carga y variante secundaria. */
import { ActivityIndicator, Pressable, StyleSheet, Text } from 'react-native';

import { colores, espacio, radio, texto } from '../tema/tema';

interface Props {
  titulo: string;
  onPress: () => void;
  cargando?: boolean;
  deshabilitado?: boolean;
  variante?: 'primario' | 'secundario' | 'peligro';
}

export function Boton({ titulo, onPress, cargando, deshabilitado, variante = 'primario' }: Props) {
  const inactivo = cargando || deshabilitado;
  const esPrimario = variante === 'primario';

  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      disabled={inactivo}
      style={({ pressed }) => [
        estilos.base,
        estilos[variante],
        pressed && estilos.presionado,
        inactivo && estilos.inactivo,
      ]}
    >
      {cargando ? (
        <ActivityIndicator color={esPrimario ? colores.blanco : colores.primario} />
      ) : (
        <Text style={[estilos.texto, !esPrimario && { color: estilos[variante].borderColor }]}>
          {titulo}
        </Text>
      )}
    </Pressable>
  );
}

const estilos = StyleSheet.create({
  base: {
    minHeight: 48,
    borderRadius: radio.m,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: espacio.m,
    borderWidth: 1.5,
  },
  primario: { backgroundColor: colores.primario, borderColor: colores.primario },
  secundario: { backgroundColor: colores.superficie, borderColor: colores.primario },
  peligro: { backgroundColor: colores.superficie, borderColor: colores.error },
  presionado: { opacity: 0.85 },
  inactivo: { opacity: 0.5 },
  texto: { color: colores.blanco, fontSize: texto.subtitulo, fontWeight: '600' },
});
