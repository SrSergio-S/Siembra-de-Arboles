/** Campo de texto con etiqueta, usado en todos los formularios. */
import { StyleSheet, Text, TextInput, type TextInputProps, View } from 'react-native';

import { colores, espacio, radio, texto } from '../tema/tema';

interface Props extends TextInputProps {
  etiqueta: string;
  ayuda?: string;
}

export function CampoTexto({ etiqueta, ayuda, style, ...propsInput }: Props) {
  return (
    <View style={estilos.contenedor}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <TextInput
        placeholderTextColor={colores.textoSecundario}
        style={[estilos.input, propsInput.multiline && estilos.multilinea, style]}
        {...propsInput}
      />
      {ayuda ? <Text style={estilos.ayuda}>{ayuda}</Text> : null}
    </View>
  );
}

const estilos = StyleSheet.create({
  contenedor: { marginBottom: espacio.m },
  etiqueta: {
    fontSize: texto.pequeno,
    fontWeight: '600',
    color: colores.texto,
    marginBottom: espacio.xs,
  },
  input: {
    minHeight: 48,
    borderWidth: 1,
    borderColor: colores.borde,
    borderRadius: radio.s,
    paddingHorizontal: espacio.m,
    backgroundColor: colores.superficie,
    fontSize: texto.normal,
    color: colores.texto,
  },
  multilinea: { minHeight: 90, paddingTop: espacio.s, textAlignVertical: 'top' },
  ayuda: { fontSize: texto.pequeno, color: colores.textoSecundario, marginTop: espacio.xs },
});
