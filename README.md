# Siembra de Árboles 🌳

Aplicación móvil para registrar los árboles que se siembran, organizar
jornadas de siembra y hacer seguimiento a su crecimiento.

```
App móvil (mobile/)  ──HTTP──▶  API en Python (backend/)  ──▶  MySQL
Expo + TypeScript               FastAPI, POO por capas
```

El celular no se conecta directo a MySQL: siempre pasa por la API.

## Funciones

- Registro e inicio de sesión (voluntarios y administradores).
- Inicio con total de árboles, tasa de supervivencia y árboles por estado.
- Zonas de siembra y los árboles de cada zona.
- Registrar un árbol con especie, zona, jornada y ubicación GPS.
- Seguimiento de cada árbol (estado, altura, observaciones) e historial.
- Jornadas de siembra. Los administradores crean zonas y jornadas.

## Estructura

```
backend/
├── app/
│   ├── api/            Rutas de la API, formato del JSON y manejo de errores
│   ├── services/       Reglas del negocio
│   ├── repositories/   Consultas SQL
│   ├── database/       Conexión a MySQL
│   ├── models/         Clases: Usuario, Especie, Zona, Jornada, Arbol, Seguimiento
│   ├── utils/          Validaciones y seguridad (contraseñas y tokens)
│   ├── config/         Lectura del archivo .env
│   └── exceptions.py   Errores de la aplicación
├── database/           schema.sql (tablas) y datos_iniciales.sql (especies)
├── scripts/            Crear la base de datos y el administrador
└── tests/              Pruebas de las reglas del negocio

mobile/
├── App.tsx
└── src/
    ├── pantallas/      Una pantalla por archivo
    ├── componentes/    Botón, campo de texto, selector, tarjetas
    ├── navegacion/     Pestañas y orden de las pantallas
    ├── servicios/      Clases que llaman a la API
    ├── api/            ClienteHttp: hace las peticiones
    ├── contexto/       Sesión del usuario
    ├── modelos/        Tipos de datos
    ├── hooks/          useCarga: carga de datos
    ├── tema/           Colores y tamaños
    ├── utilidades/     Fechas y GPS
    ├── almacenamiento/ Guarda la sesión en el celular
    └── config/         Dirección de la API
```

## Requisitos

- Python 3.10 o superior
- Node.js (versión LTS)
- XAMPP (MySQL) encendido
- Expo Go en el celular, conectado a la misma red Wi-Fi que el computador

## Cómo ejecutar

### 1. API (terminal 1)

```bash
cd backend
```

```bash
python -m venv .venv
```

```bash
.venv\Scripts\activate
```

```bash
pip install -r requirements.txt
```

Copie `.env.example` como `.env` y complete `API_SECRET_KEY` con una clave generada así:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Cree la base de datos y el administrador (solo la primera vez):

```bash
python -m scripts.inicializar_bd
```

```bash
python -m scripts.crear_admin
```

Encienda la API:

```bash
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

Las rutas de la API se pueden ver y probar en http://localhost:8000/docs

### 2. App (terminal 2)

```bash
cd mobile
```

```bash
npm install
```

```bash
npx expo start
```

Escanee el código QR con Expo Go. Presionando `w` se abre en el navegador.

### Pruebas

```bash
cd backend
```

```bash
pytest
```

## Problemas comunes

| Problema | Solución |
| --- | --- |
| "No se pudo conectar con la API" | Encienda la API, use la misma red Wi-Fi y permita Python en el Firewall de Windows (redes privadas). |
| No aparecen los botones para crear zonas o jornadas | Inicie sesión con la cuenta de administrador. |
| La app no encuentra la API | Escriba la IP del computador en `URL_MANUAL`, en `mobile/src/config/entorno.ts`. |
