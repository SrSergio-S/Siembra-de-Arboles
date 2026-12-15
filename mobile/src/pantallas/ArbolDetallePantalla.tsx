/** Detalle de un árbol: datos, historial y formulario de seguimiento. */
import { useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import {
  Cargando,
  EtiquetaEstado,
  MensajeError,
  MensajeExito,
  Pantalla,
  Tarjeta,
  Titulo,
  Vacio,
} from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { CampoTexto } from '../componentes/CampoTexto';
import { Selector } from '../componentes/Selector';
import { useCarga } from '../hooks/useCarga';
import type { EstadoArbol } from '../modelos/tipos';
import type { PropsRaiz } from '../navegacion/tipos';
import { servicios } from '../servicios';
import { colores, ESTADOS, espacio, texto } from '../tema/tema';
import { formatearFecha, mensajeDeError, textoANumero, textoOpcional } from '../utilidades/formato';

const OPCIONES_ESTADO = (Object.keys(ESTADOS) as EstadoArbol[]).map((estado) => ({
  valor: estado,
  etiqueta: ESTADOS[estado].etiqueta,
}));

export function ArbolDetallePantalla({ route }: PropsRaiz<'ArbolDetalle'>) {
  const { arbolId } = route.params;

  const { datos, cargando, error, recargar } = useCarga(async () => {
    const arbol = await servicios.arboles.obtener(arbolId);
    const [historial, especies, zona] = await Promise.all([
      servicios.arboles.historial(arbolId),
      servicios.catalogo.listarEspecies(),
      servicios.catalogo.obtenerZona(arbol.zona_id),
    ]);
    const especie = especies.find((e) => e.id === arbol.especie_id) ?? null;
    return { arbol, historial, especie, zona };
  });

  if (cargando && !datos) return <Cargando />;
  if (!datos) {
    return (
      <Pantalla onRecargar={recargar}>
        <MensajeError mensaje={error} />
      </Pantalla>
    );
  }

  const { arbol, historial, especie, zona } = datos;

  return (
    <Pantalla onRecargar={recargar} recargando={cargando}>
      <Tarjeta>
        <View style={estilos.fila}>
          <Text style={estilos.titulo}>{especie?.nombre_comun ?? 'Árbol'}</Text>
          <EtiquetaEstado estado={arbol.estado} />
        </View>
        {especie?.nombre_cientifico ? (
          <Text style={estilos.cientifico}>{especie.nombre_cientifico}</Text>
        ) : null}
        <Dato etiqueta="Código" valor={`#${arbol.id}`} />
        <Dato etiqueta="Zona" valor={`${zona.nombre} (${zona.municipio})`} />
        <Dato etiqueta="Sembrado" valor={formatearFecha(arbol.fecha_siembra)} />
        {arbol.latitud !== null ? (
          <Dato etiqueta="Ubicación" valor={`${arbol.latitud}, ${arbol.longitud}`} />
        ) : null}
        {arbol.notas ? <Dato etiqueta="Notas" valor={arbol.notas} /> : null}
      </Tarjeta>

      {arbol.estado !== 'muerto' ? (
        <FormularioSeguimiento arbolId={arbol.id} alGuardar={recargar} />
      ) : null}

      <Titulo>Historial de seguimiento</Titulo>
      {historial.length === 0 ? <Vacio mensaje="Sin seguimientos todavía." /> : null}
      {historial.map((s) => (
        <Tarjeta key={s.id}>
          <View style={estilos.fila}>
            <Text style={estilos.fecha}>{formatearFecha(s.fecha)}</Text>
            <EtiquetaEstado estado={s.estado} />
          </View>
          {s.altura_cm !== null ? <Dato etiqueta="Altura" valor={`${s.altura_cm} cm`} /> : null}
          {s.observaciones ? <Text style={estilos.observacion}>{s.observaciones}</Text> : null}
        </Tarjeta>
      ))}
    </Pantalla>
  );
}

/** Formulario para registrar una nueva visita de control. */
function FormularioSeguimiento({
  arbolId,
  alGuardar,
}: {
  arbolId: number;
  alGuardar: () => Promise<void>;
}) {
  const [estado, setEstado] = useState<EstadoArbol>('creciendo');
  const [altura, setAltura] = useState('');
  const [observaciones, setObservaciones] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [exito, setExito] = useState<string | null>(null);

  async function guardar() {
    const alturaCm = textoANumero(altura);
    if (Number.isNaN(alturaCm)) {
      setError('La altura debe ser un número.');
      return;
    }
    setEnviando(true);
    setError(null);
    setExito(null);
    try {
      await servicios.arboles.registrarSeguimiento(arbolId, {
        estado,
        altura_cm: alturaCm,
        observaciones: textoOpcional(observaciones),
      });
      setAltura('');
      setObservaciones('');
      setExito('Seguimiento registrado.');
      await alGuardar();
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <>
      <Titulo>Registrar seguimiento</Titulo>
      <Tarjeta>
        <MensajeError mensaje={error} />
        <MensajeExito mensaje={exito} />
        <Selector
          etiqueta="Estado observado"
          opciones={OPCIONES_ESTADO}
          seleccionado={estado}
          onCambiar={setEstado}
        />
        <CampoTexto
          etiqueta="Altura (cm)"
          value={altura}
          onChangeText={setAltura}
          keyboardType="decimal-pad"
          placeholder="Opcional"
        />
        <CampoTexto
          etiqueta="Observaciones"
          value={observaciones}
          onChangeText={setObservaciones}
          multiline
          placeholder="Riego, plagas, poda..."
        />
        <Boton titulo="Guardar seguimiento" onPress={guardar} cargando={enviando} />
      </Tarjeta>
    </>
  );
}

function Dato({ etiqueta, valor }: { etiqueta: string; valor: string }) {
  return (
    <Text style={estilos.dato}>
      <Text style={estilos.datoEtiqueta}>{etiqueta}: </Text>
      {valor}
    </Text>
  );
}

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  titulo: { fontSize: texto.titulo, fontWeight: '700', color: colores.texto, flexShrink: 1 },
  cientifico: {
    fontStyle: 'italic',
    color: colores.textoSecundario,
    marginBottom: espacio.s,
    fontSize: texto.normal,
  },
  dato: { fontSize: texto.normal, color: colores.texto, marginTop: espacio.xs },
  datoEtiqueta: { fontWeight: '600' },
  fecha: { fontSize: texto.normal, fontWeight: '700', color: colores.texto },
  observacion: { fontSize: texto.normal, color: colores.textoSecundario, marginTop: espacio.xs },
});
