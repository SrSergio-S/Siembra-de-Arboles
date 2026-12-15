/** Formulario para crear una zona de siembra (solo administradores). */
import { useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { MensajeError, Pantalla } from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { CampoTexto } from '../componentes/CampoTexto';
import type { PropsRaiz } from '../navegacion/tipos';
import { servicios } from '../servicios';
import { colores, espacio, texto } from '../tema/tema';
import { mensajeDeError, textoOpcional } from '../utilidades/formato';
import { type Coordenadas, obtenerUbicacionActual } from '../utilidades/ubicacion';

export function NuevaZonaPantalla({ navigation }: PropsRaiz<'NuevaZona'>) {
  const [nombre, setNombre] = useState('');
  const [municipio, setMunicipio] = useState('');
  const [descripcion, setDescripcion] = useState('');
  const [coordenadas, setCoordenadas] = useState<Coordenadas | null>(null);
  const [buscandoGps, setBuscandoGps] = useState(false);
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function usarUbicacion() {
    setBuscandoGps(true);
    setError(null);
    try {
      setCoordenadas(await obtenerUbicacionActual());
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setBuscandoGps(false);
    }
  }

  async function guardar() {
    if (!nombre.trim() || !municipio.trim()) {
      setError('El nombre y el municipio son obligatorios.');
      return;
    }
    setEnviando(true);
    setError(null);
    try {
      await servicios.catalogo.crearZona({
        nombre,
        municipio,
        latitud: coordenadas?.latitud ?? null,
        longitud: coordenadas?.longitud ?? null,
        descripcion: textoOpcional(descripcion),
      });
      navigation.goBack(); // La lista de zonas se recarga al volver.
    } catch (e) {
      setError(mensajeDeError(e));
      setEnviando(false);
    }
  }

  return (
    <Pantalla>
      <MensajeError mensaje={error} />
      <CampoTexto etiqueta="Nombre *" value={nombre} onChangeText={setNombre} />
      <CampoTexto etiqueta="Municipio *" value={municipio} onChangeText={setMunicipio} />

      <Text style={estilos.etiqueta}>Punto de referencia (GPS)</Text>
      <View style={estilos.gps}>
        <Text style={estilos.coordenadas}>
          {coordenadas ? `${coordenadas.latitud}, ${coordenadas.longitud}` : 'Opcional'}
        </Text>
        <Boton
          titulo="Usar mi ubicación"
          variante="secundario"
          onPress={usarUbicacion}
          cargando={buscandoGps}
        />
      </View>

      <CampoTexto
        etiqueta="Descripción"
        value={descripcion}
        onChangeText={setDescripcion}
        multiline
        placeholder="Acceso, tipo de suelo, área disponible..."
      />
      <Boton titulo="Guardar zona" onPress={guardar} cargando={enviando} />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  etiqueta: {
    fontSize: texto.pequeno,
    fontWeight: '600',
    color: colores.texto,
    marginBottom: espacio.s,
  },
  gps: { gap: espacio.s, marginBottom: espacio.m },
  coordenadas: { fontSize: texto.normal, color: colores.textoSecundario },
});
