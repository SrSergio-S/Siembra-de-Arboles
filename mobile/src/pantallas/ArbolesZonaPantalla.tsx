/** Árboles sembrados en una zona. */
import { StyleSheet, Text, View } from 'react-native';

import {
  Cargando,
  EtiquetaEstado,
  MensajeError,
  Pantalla,
  Tarjeta,
  Vacio,
} from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { useCarga } from '../hooks/useCarga';
import type { PropsRaiz } from '../navegacion/tipos';
import { servicios } from '../servicios';
import { colores, espacio, texto } from '../tema/tema';
import { formatearFecha } from '../utilidades/formato';

export function ArbolesZonaPantalla({ navigation, route }: PropsRaiz<'ArbolesZona'>) {
  const { zonaId } = route.params;

  // Se piden árboles y especies a la vez para mostrar el nombre de la especie.
  const { datos, cargando, error, recargar } = useCarga(async () => {
    const [arboles, especies] = await Promise.all([
      servicios.catalogo.arbolesDeZona(zonaId),
      servicios.catalogo.listarEspecies(),
    ]);
    return { arboles, nombresEspecie: new Map(especies.map((e) => [e.id, e.nombre_comun])) };
  });

  return (
    <Pantalla onRecargar={recargar} recargando={cargando && datos !== null}>
      <Boton
        titulo="Sembrar en esta zona"
        // popTo vuelve a las pestañas existentes en lugar de apilar otra copia.
        onPress={() => navigation.popTo('Pestanas', { screen: 'Sembrar', params: { zonaId } })}
      />
      <View style={{ height: espacio.m }} />

      <MensajeError mensaje={error} />
      {cargando && !datos ? <Cargando /> : null}
      {datos?.arboles.length === 0 ? <Vacio mensaje="Aún no hay árboles en esta zona." /> : null}

      {datos?.arboles.map((arbol) => (
        <Tarjeta
          key={arbol.id}
          onPress={() => navigation.navigate('ArbolDetalle', { arbolId: arbol.id })}
        >
          <View style={estilos.fila}>
            <Text style={estilos.nombre}>
              #{arbol.id} · {datos.nombresEspecie.get(arbol.especie_id) ?? 'Especie'}
            </Text>
            <EtiquetaEstado estado={arbol.estado} />
          </View>
          <Text style={estilos.detalle}>Sembrado el {formatearFecha(arbol.fecha_siembra)}</Text>
        </Tarjeta>
      ))}
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  nombre: { fontSize: texto.subtitulo, fontWeight: '700', color: colores.texto, flexShrink: 1 },
  detalle: { fontSize: texto.normal, color: colores.textoSecundario, marginTop: espacio.xs },
});
