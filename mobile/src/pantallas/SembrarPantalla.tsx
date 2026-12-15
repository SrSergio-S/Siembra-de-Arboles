/** Formulario para registrar un árbol recién sembrado. */
import { useEffect, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { Cargando, MensajeError, MensajeExito, Pantalla } from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { CampoTexto } from '../componentes/CampoTexto';
import { Selector } from '../componentes/Selector';
import { useCarga } from '../hooks/useCarga';
import type { PropsPestana } from '../navegacion/tipos';
import { servicios } from '../servicios';
import { colores, espacio, texto } from '../tema/tema';
import { formatearFecha, mensajeDeError, textoOpcional } from '../utilidades/formato';
import { type Coordenadas, obtenerUbicacionActual } from '../utilidades/ubicacion';

/** Valor del selector de jornada que significa "sin jornada". */
const SIN_JORNADA = 0;

export function SembrarPantalla({ navigation, route }: PropsPestana<'Sembrar'>) {
  const { datos, cargando, error: errorCarga } = useCarga(async () => {
    const [especies, zonas, jornadas] = await Promise.all([
      servicios.catalogo.listarEspecies(),
      servicios.catalogo.listarZonas(),
      servicios.jornadas.proximas(),
    ]);
    return { especies, zonas, jornadas };
  });

  const [especieId, setEspecieId] = useState<number | null>(null);
  const [zonaId, setZonaId] = useState<number | null>(null);
  const [jornadaId, setJornadaId] = useState<number>(SIN_JORNADA);
  const [coordenadas, setCoordenadas] = useState<Coordenadas | null>(null);
  const [notas, setNotas] = useState('');
  const [buscandoGps, setBuscandoGps] = useState(false);
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [exito, setExito] = useState<string | null>(null);

  // Si se llega desde una zona ("Sembrar en esta zona"), se preselecciona.
  const zonaRecibida = route.params?.zonaId;
  useEffect(() => {
    if (zonaRecibida) setZonaId(zonaRecibida);
  }, [zonaRecibida]);

  // Al cambiar de zona, la jornada elegida podría no corresponder.
  useEffect(() => setJornadaId(SIN_JORNADA), [zonaId]);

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
    if (!especieId || !zonaId) {
      setError('Seleccione la especie y la zona.');
      return;
    }
    setEnviando(true);
    setError(null);
    setExito(null);
    try {
      const arbol = await servicios.arboles.sembrar({
        especie_id: especieId,
        zona_id: zonaId,
        jornada_id: jornadaId === SIN_JORNADA ? null : jornadaId,
        latitud: coordenadas?.latitud ?? null,
        longitud: coordenadas?.longitud ?? null,
        notas: textoOpcional(notas),
      });
      setExito(`¡Árbol #${arbol.id} registrado! Gracias por sembrar 🌱`);
      setEspecieId(null);
      setCoordenadas(null);
      setNotas('');
      navigation.navigate('ArbolDetalle', { arbolId: arbol.id });
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  if (cargando && !datos) return <Cargando />;

  const jornadasDeZona = datos?.jornadas.filter((j) => j.zona_id === zonaId) ?? [];

  return (
    <Pantalla>
      <MensajeError mensaje={errorCarga ?? error} />
      <MensajeExito mensaje={exito} />

      <Selector
        etiqueta="Especie *"
        opciones={(datos?.especies ?? []).map((e) => ({ valor: e.id, etiqueta: e.nombre_comun }))}
        seleccionado={especieId}
        onCambiar={setEspecieId}
        vacio="No hay especies. Un administrador debe agregarlas."
      />
      <Selector
        etiqueta="Zona *"
        opciones={(datos?.zonas ?? []).map((z) => ({ valor: z.id, etiqueta: z.nombre }))}
        seleccionado={zonaId}
        onCambiar={setZonaId}
        vacio="No hay zonas. Un administrador debe crearlas."
      />
      {jornadasDeZona.length > 0 ? (
        <Selector
          etiqueta="Jornada"
          opciones={[
            { valor: SIN_JORNADA, etiqueta: 'Ninguna' },
            ...jornadasDeZona.map((j) => ({
              valor: j.id,
              etiqueta: `${j.nombre} (${formatearFecha(j.fecha)})`,
            })),
          ]}
          seleccionado={jornadaId}
          onCambiar={setJornadaId}
        />
      ) : null}

      <Text style={estilos.etiqueta}>Ubicación GPS</Text>
      <View style={estilos.gps}>
        <Text style={estilos.coordenadas}>
          {coordenadas
            ? `${coordenadas.latitud}, ${coordenadas.longitud}`
            : 'Sin ubicación (opcional)'}
        </Text>
        <Boton
          titulo={coordenadas ? 'Actualizar' : 'Usar mi ubicación'}
          variante="secundario"
          onPress={usarUbicacion}
          cargando={buscandoGps}
        />
      </View>

      <CampoTexto
        etiqueta="Notas"
        value={notas}
        onChangeText={setNotas}
        multiline
        placeholder="Tamaño de la plántula, tipo de suelo..."
      />
      <Boton titulo="Registrar árbol" onPress={guardar} cargando={enviando} />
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
