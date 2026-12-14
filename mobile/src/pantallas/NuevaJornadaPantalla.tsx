/** Formulario para programar una jornada de siembra (solo administradores). */
import { useState } from 'react';

import { Cargando, MensajeError, Pantalla } from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { CampoTexto } from '../componentes/CampoTexto';
import { Selector } from '../componentes/Selector';
import { useCarga } from '../hooks/useCarga';
import type { PropsRaiz } from '../navegacion/tipos';
import { servicios } from '../servicios';
import { esFechaValida, hoyIso, mensajeDeError, textoOpcional } from '../utilidades/formato';

export function NuevaJornadaPantalla({ navigation }: PropsRaiz<'NuevaJornada'>) {
  const { datos: zonas, cargando } = useCarga(() => servicios.catalogo.listarZonas());

  const [nombre, setNombre] = useState('');
  const [fecha, setFecha] = useState(hoyIso());
  const [zonaId, setZonaId] = useState<number | null>(null);
  const [descripcion, setDescripcion] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function guardar() {
    if (!nombre.trim() || !zonaId) {
      setError('Escriba el nombre y elija la zona.');
      return;
    }
    if (!esFechaValida(fecha)) {
      setError('La fecha debe tener el formato AAAA-MM-DD, por ejemplo 2027-03-21.');
      return;
    }
    setEnviando(true);
    setError(null);
    try {
      await servicios.jornadas.programar({
        nombre,
        fecha,
        zona_id: zonaId,
        descripcion: textoOpcional(descripcion),
      });
      navigation.goBack();
    } catch (e) {
      setError(mensajeDeError(e));
      setEnviando(false);
    }
  }

  if (cargando && !zonas) return <Cargando />;

  return (
    <Pantalla>
      <MensajeError mensaje={error} />
      <CampoTexto
        etiqueta="Nombre *"
        value={nombre}
        onChangeText={setNombre}
        placeholder="Ej. Siembra Día del Árbol"
      />
      <CampoTexto
        etiqueta="Fecha *"
        value={fecha}
        onChangeText={setFecha}
        placeholder="AAAA-MM-DD"
        ayuda="Formato AAAA-MM-DD. No puede ser una fecha pasada."
        autoCapitalize="none"
      />
      <Selector
        etiqueta="Zona *"
        opciones={(zonas ?? []).map((z) => ({ valor: z.id, etiqueta: z.nombre }))}
        seleccionado={zonaId}
        onCambiar={setZonaId}
        vacio="Primero debe crear una zona."
      />
      <CampoTexto
        etiqueta="Descripción"
        value={descripcion}
        onChangeText={setDescripcion}
        multiline
        placeholder="Punto de encuentro, qué llevar..."
      />
      <Boton titulo="Programar jornada" onPress={guardar} cargando={enviando} />
    </Pantalla>
  );
}
