/** Lista de zonas de siembra. Los administradores pueden crear nuevas. */
import { StyleSheet, Text, View } from 'react-native';

import { Cargando, MensajeError, Pantalla, Tarjeta, Vacio } from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { useSesion } from '../contexto/SesionContexto';
import { useCarga } from '../hooks/useCarga';
import type { PropsPestana } from '../navegacion/tipos';
import { servicios } from '../servicios';
import { colores, espacio, texto } from '../tema/tema';

export function ZonasPantalla({ navigation }: PropsPestana<'Zonas'>) {
  const { esAdmin } = useSesion();
  const { datos: zonas, cargando, error, recargar } = useCarga(() =>
    servicios.catalogo.listarZonas(),
  );

  return (
    <Pantalla onRecargar={recargar} recargando={cargando && zonas !== null}>
      {esAdmin ? (
        <View style={estilos.accion}>
          <Boton
            titulo="+ Nueva zona"
            variante="secundario"
            onPress={() => navigation.navigate('NuevaZona')}
          />
        </View>
      ) : null}

      <MensajeError mensaje={error} />
      {cargando && !zonas ? <Cargando /> : null}
      {zonas?.length === 0 ? <Vacio mensaje="Todavía no hay zonas registradas." /> : null}

      {zonas?.map((zona) => (
        <Tarjeta
          key={zona.id}
          onPress={() => navigation.navigate('ArbolesZona', { zonaId: zona.id, nombre: zona.nombre })}
        >
          <Text style={estilos.nombre}>{zona.nombre}</Text>
          <Text style={estilos.detalle}>📍 {zona.municipio}</Text>
          {zona.descripcion ? <Text style={estilos.detalle}>{zona.descripcion}</Text> : null}
        </Tarjeta>
      ))}
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  accion: { marginBottom: espacio.m },
  nombre: { fontSize: texto.subtitulo, fontWeight: '700', color: colores.texto },
  detalle: { fontSize: texto.normal, color: colores.textoSecundario, marginTop: 2 },
});
