/** Pantalla de inicio: saludo y estadísticas generales de la siembra. */
import { StyleSheet, Text, View } from 'react-native';

import { Cargando, MensajeError, Pantalla, Tarjeta, Titulo } from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { useSesion } from '../contexto/SesionContexto';
import { useCarga } from '../hooks/useCarga';
import type { EstadoArbol } from '../modelos/tipos';
import type { PropsPestana } from '../navegacion/tipos';
import { servicios } from '../servicios';
import { colores, ESTADOS, espacio, radio, texto } from '../tema/tema';

export function InicioPantalla({ navigation }: PropsPestana<'Inicio'>) {
  const { usuario } = useSesion();
  const { datos, cargando, error, recargar } = useCarga(() => servicios.arboles.estadisticas());

  return (
    <Pantalla onRecargar={recargar} recargando={cargando && datos !== null}>
      <Text style={estilos.saludo}>Hola, {usuario?.nombre.split(' ')[0]} 👋</Text>
      <MensajeError mensaje={error} />

      {cargando && !datos ? <Cargando /> : null}
      {datos ? (
        <>
          <View style={estilos.fila}>
            <Indicador valor={String(datos.total_arboles)} etiqueta="Árboles sembrados" />
            <Indicador valor={`${datos.tasa_supervivencia}%`} etiqueta="Supervivencia" />
          </View>

          <Titulo>Árboles por estado</Titulo>
          <Tarjeta>
            {(Object.keys(ESTADOS) as EstadoArbol[]).map((estado) => (
              <BarraEstado
                key={estado}
                estado={estado}
                cantidad={datos.por_estado[estado] ?? 0}
                total={datos.total_arboles}
              />
            ))}
          </Tarjeta>
        </>
      ) : null}

      <View style={{ height: espacio.m }} />
      <Boton titulo="Sembrar un árbol" onPress={() => navigation.navigate('Sembrar')} />
    </Pantalla>
  );
}

function Indicador({ valor, etiqueta }: { valor: string; etiqueta: string }) {
  return (
    <View style={estilos.indicador}>
      <Text style={estilos.valor}>{valor}</Text>
      <Text style={estilos.etiquetaIndicador}>{etiqueta}</Text>
    </View>
  );
}

function BarraEstado({
  estado,
  cantidad,
  total,
}: {
  estado: EstadoArbol;
  cantidad: number;
  total: number;
}) {
  const porcentaje = total > 0 ? (cantidad / total) * 100 : 0;
  const { etiqueta, color } = ESTADOS[estado];
  return (
    <View style={estilos.barraFila}>
      <View style={estilos.barraEncabezado}>
        <Text style={estilos.barraEtiqueta}>{etiqueta}</Text>
        <Text style={estilos.barraCantidad}>{cantidad}</Text>
      </View>
      <View style={estilos.barraFondo}>
        <View style={[estilos.barraRelleno, { width: `${porcentaje}%`, backgroundColor: color }]} />
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  saludo: {
    fontSize: texto.titulo,
    fontWeight: '700',
    color: colores.texto,
    marginBottom: espacio.m,
  },
  fila: { flexDirection: 'row', gap: espacio.s + 4, marginBottom: espacio.s },
  indicador: {
    flex: 1,
    backgroundColor: colores.primario,
    borderRadius: radio.m,
    padding: espacio.m,
  },
  valor: { fontSize: texto.grande, fontWeight: '800', color: colores.blanco },
  etiquetaIndicador: { fontSize: texto.pequeno, color: colores.primarioClaro, marginTop: 2 },
  barraFila: { marginBottom: espacio.s + 4 },
  barraEncabezado: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 4 },
  barraEtiqueta: { fontSize: texto.normal, color: colores.texto },
  barraCantidad: { fontSize: texto.normal, fontWeight: '700', color: colores.texto },
  barraFondo: { height: 10, borderRadius: 5, backgroundColor: colores.primarioClaro },
  barraRelleno: { height: 10, borderRadius: 5 },
});
