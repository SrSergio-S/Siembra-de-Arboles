/** Pantalla para crear una cuenta de voluntario. */
import { useState } from 'react';

import { MensajeError, Pantalla } from '../componentes/Basicos';
import { Boton } from '../componentes/Boton';
import { CampoTexto } from '../componentes/CampoTexto';
import { useSesion } from '../contexto/SesionContexto';
import { mensajeDeError } from '../utilidades/formato';

export function RegistroPantalla() {
  const { registrar } = useSesion();
  const [nombre, setNombre] = useState('');
  const [correo, setCorreo] = useState('');
  const [contrasena, setContrasena] = useState('');
  const [confirmacion, setConfirmacion] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /** Validación rápida en el celular; la API vuelve a validar todo. */
  function validar(): string | null {
    if (!nombre.trim() || !correo.trim()) return 'Complete su nombre y correo.';
    if (contrasena.length < 8) return 'La contraseña debe tener al menos 8 caracteres.';
    if (contrasena !== confirmacion) return 'Las contraseñas no coinciden.';
    return null;
  }

  async function crearCuenta() {
    const problema = validar();
    if (problema) {
      setError(problema);
      return;
    }
    setEnviando(true);
    setError(null);
    try {
      await registrar(nombre, correo, contrasena);
    } catch (e) {
      setError(mensajeDeError(e));
      setEnviando(false);
    }
  }

  return (
    <Pantalla>
      <MensajeError mensaje={error} />
      <CampoTexto etiqueta="Nombre completo" value={nombre} onChangeText={setNombre} />
      <CampoTexto
        etiqueta="Correo"
        value={correo}
        onChangeText={setCorreo}
        keyboardType="email-address"
        autoCapitalize="none"
      />
      <CampoTexto
        etiqueta="Contraseña"
        value={contrasena}
        onChangeText={setContrasena}
        secureTextEntry
        ayuda="Mínimo 8 caracteres, con letras y números."
      />
      <CampoTexto
        etiqueta="Repita la contraseña"
        value={confirmacion}
        onChangeText={setConfirmacion}
        secureTextEntry
      />
      <Boton titulo="Crear cuenta" onPress={crearCuenta} cargando={enviando} />
    </Pantalla>
  );
}
