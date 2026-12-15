/** Pantalla de inicio de sesión. */
import { useState } from 'react';
import { KeyboardAvoidingView, Platform, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { MensajeError } from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { CampoTexto } from '../componentes/CampoTexto';
import { useSesion } from '../contexto/SesionContexto';
import type { PropsRaiz } from '../navegacion/tipos';
import { colores, espacio, texto } from '../tema/tema';
import { mensajeDeError } from '../utilidades/formato';

export function LoginPantalla({ navigation }: PropsRaiz<'Login'>) {
  const { iniciarSesion } = useSesion();
  const [correo, setCorreo] = useState('');
  const [contrasena, setContrasena] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function entrar() {
    if (!correo.trim() || !contrasena) {
      setError('Escriba su correo y contraseña.');
      return;
    }
    setEnviando(true);
    setError(null);
    try {
      await iniciarSesion(correo, contrasena);
      // Al cambiar el usuario, la navegación muestra las pestañas sola.
    } catch (e) {
      setError(mensajeDeError(e));
      setEnviando(false);
    }
  }

  return (
    <SafeAreaView style={estilos.fondo}>
      <KeyboardAvoidingView
        style={estilos.contenido}
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
        <View style={estilos.encabezado}>
          <Text style={estilos.logo}>🌳</Text>
          <Text style={estilos.titulo}>Siembra de Árboles</Text>
          <Text style={estilos.subtitulo}>Registra y cuida cada árbol que siembras</Text>
        </View>

        <MensajeError mensaje={error} />
        <CampoTexto
          etiqueta="Correo"
          value={correo}
          onChangeText={setCorreo}
          placeholder="tu@correo.com"
          keyboardType="email-address"
          autoCapitalize="none"
          autoComplete="email"
        />
        <CampoTexto
          etiqueta="Contraseña"
          value={contrasena}
          onChangeText={setContrasena}
          placeholder="••••••••"
          secureTextEntry
          onSubmitEditing={entrar}
        />
        <Boton titulo="Iniciar sesión" onPress={entrar} cargando={enviando} />
        <View style={{ height: espacio.s + 4 }} />
        <Boton
          titulo="Crear una cuenta"
          variante="secundario"
          onPress={() => navigation.navigate('Registro')}
        />
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: colores.fondo },
  contenido: { flex: 1, justifyContent: 'center', padding: espacio.l },
  encabezado: { alignItems: 'center', marginBottom: espacio.xl },
  logo: { fontSize: 56 },
  titulo: { fontSize: texto.titulo + 4, fontWeight: '800', color: colores.primarioOscuro },
  subtitulo: { fontSize: texto.normal, color: colores.textoSecundario, marginTop: espacio.xs },
});
