/** Próximas jornadas de siembra. Los administradores pueden programar nuevas. */
import { StyleSheet, Text, View } from 'react-native';

import { Cargando, MensajeError, Pantalla, Tarjeta, Vacio } from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { useSesion } from '../contexto/SesionContexto';
import { useCarga } from '../hooks/useCarga';
import type { PropsPestana } from '../navegacion/tipos';
import { servicios } from '../servicios';
import { colores, espacio, texto } from '../tema/tema';
import { formatearFecha } from '../utilidades/formato';

export function JornadasPantalla({ navigation }: PropsPestana<'Jornadas'>) {
  const { esAdmin } = useSesion();
  const { datos, cargando, error, recargar } = useCarga(async () => {
    const [jornadas, zonas] = await Promise.all([
      servicios.jornadas.proximas(),
      servicios.catalogo.listarZonas(),
    ]);
    return { jornadas, zonas: new Map(zonas.map((z) => [z.id, z])) };
  });

  return (
    <Pantalla onRecargar={recargar} recargando={cargando && datos !== null}>
      {esAdmin ? (
        <View style={estilos.accion}>
          <Boton
            titulo="+ Programar jornada"
            variante="secundario"
            onPress={() => navigation.navigate('NuevaJornada')}
          />
        </View>
      ) : null}

      <MensajeError mensaje={error} />
      {cargando && !datos ? <Cargando /> : null}
      {datos?.jornadas.length === 0 ? <Vacio mensaje="No hay jornadas programadas." /> : null}

      {datos?.jornadas.map((jornada) => {
        const zona = datos.zonas.get(jornada.zona_id);
        return (
          <Tarjeta key={jornada.id}>
            <Text style={estilos.fecha}>📅 {formatearFecha(jornada.fecha)}</Text>
            <Text style={estilos.nombre}>{jornada.nombre}</Text>
            {zona ? (
              <Text style={estilos.detalle}>
                📍 {zona.nombre}, {zona.municipio}
              </Text>
            ) : null}
            {jornada.descripcion ? (
              <Text style={estilos.detalle}>{jornada.descripcion}</Text>
            ) : null}
          </Tarjeta>
        );
      })}
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  accion: { marginBottom: espacio.m },
  fecha: { fontSize: texto.pequeno, fontWeight: '700', color: colores.primario },
  nombre: { fontSize: texto.subtitulo, fontWeight: '700', color: colores.texto, marginTop: 2 },
  detalle: { fontSize: texto.normal, color: colores.textoSecundario, marginTop: 2 },
});
