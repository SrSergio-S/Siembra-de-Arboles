/** Datos del usuario y cierre de sesión. */
import { StyleSheet, Text } from 'react-native';

import { Pantalla, Tarjeta } from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { URL_API } from '../config/entorno';
import { useSesion } from '../contexto/SesionContexto';
import { colores, espacio, texto } from '../tema/tema';

export function PerfilPantalla() {
  const { usuario, esAdmin, cerrarSesion } = useSesion();
  if (!usuario) return null;

  return (
    <Pantalla>
      <Tarjeta>
        <Text style={estilos.nombre}>{usuario.nombre}</Text>
        <Text style={estilos.detalle}>{usuario.correo}</Text>
        <Text style={estilos.rol}>{esAdmin ? 'Administrador' : 'Voluntario'}</Text>
      </Tarjeta>
      <Text style={estilos.servidor}>Servidor: {URL_API}</Text>
      <Boton titulo="Cerrar sesión" variante="peligro" onPress={() => void cerrarSesion()} />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  nombre: { fontSize: texto.titulo, fontWeight: '700', color: colores.texto },
  detalle: { fontSize: texto.normal, color: colores.textoSecundario, marginTop: 2 },
  rol: { fontSize: texto.pequeno, fontWeight: '700', color: colores.primario, marginTop: espacio.s },
  servidor: {
    fontSize: texto.pequeno,
    color: colores.textoSecundario,
    textAlign: 'center',
    marginVertical: espacio.m,
  },
});
