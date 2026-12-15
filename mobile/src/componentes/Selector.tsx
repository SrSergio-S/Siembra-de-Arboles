/**
 * Selector de una opción mostrado como "chips" (botones redondeados).
 * Se usa para elegir especie, zona o estado sin librerías externas.
 */
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import { colores, espacio, radio, texto } from '../tema/tema';

export interface Opcion<T> {
  valor: T;
  etiqueta: string;
}

interface Props<T> {
  etiqueta: string;
  opciones: Opcion<T>[];
  seleccionado: T | null;
  onCambiar: (valor: T) => void;
  vacio?: string;
}

export function Selector<T extends string | number>({
  etiqueta,
  opciones,
  seleccionado,
  onCambiar,
  vacio = 'No hay opciones disponibles.',
}: Props<T>) {
  return (
    <View style={estilos.contenedor}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      {opciones.length === 0 ? (
        <Text style={estilos.vacio}>{vacio}</Text>
      ) : (
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          {opciones.map((opcion) => {
            const activo = opcion.valor === seleccionado;
            return (
              <Pressable
                key={String(opcion.valor)}
                accessibilityRole="radio"
                accessibilityState={{ selected: activo }}
                onPress={() => onCambiar(opcion.valor)}
                style={[estilos.chip, activo && estilos.chipActivo]}
              >
                <Text style={[estilos.textoChip, activo && estilos.textoActivo]}>
                  {opcion.etiqueta}
                </Text>
              </Pressable>
            );
          })}
        </ScrollView>
      )}
    </View>
  );
}

const estilos = StyleSheet.create({
  contenedor: { marginBottom: espacio.m },
  etiqueta: {
    fontSize: texto.pequeno,
    fontWeight: '600',
    color: colores.texto,
    marginBottom: espacio.s,
  },
  chip: {
    paddingHorizontal: espacio.m,
    paddingVertical: espacio.s + 2,
    borderRadius: radio.l,
    borderWidth: 1,
    borderColor: colores.borde,
    backgroundColor: colores.superficie,
    marginRight: espacio.s,
  },
  chipActivo: { backgroundColor: colores.primario, borderColor: colores.primario },
  textoChip: { fontSize: texto.normal, color: colores.texto },
  textoActivo: { color: colores.blanco, fontWeight: '600' },
  vacio: { color: colores.textoSecundario, fontSize: texto.pequeno },
});
