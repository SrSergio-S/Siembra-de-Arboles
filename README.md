# Siembra de Árboles 🌳

Aplicación móvil para registrar árboles sembrados, organizar jornadas de
siembra y hacer seguimiento a su crecimiento.

```
📱 mobile/  (Expo + React Native + TypeScript)  ──HTTP/JSON──▶  🐍 backend/  (Python + FastAPI)  ──▶  🗄️ MySQL
   se abre en el celular con Expo Go                              POO por capas
```

> 📘 **Para entender o explicar el código, lea [GUIA_DEL_CODIGO.md](GUIA_DEL_CODIGO.md).**

El celular **nunca** se conecta directo a MySQL: siempre pasa por la API de
Python. Así la contraseña de la base de datos no viaja dentro de la app.

## Funciones

- Registro e inicio de sesión (voluntarios y administradores).
- Panel de inicio con árboles sembrados, tasa de supervivencia y árboles por estado.
- Zonas de siembra y los árboles de cada zona.
- Registro de un árbol con especie, zona, jornada y **ubicación GPS**.
- Seguimiento de cada árbol: estado, altura e historial.
- Jornadas de siembra. Los administradores crean zonas y jornadas.

## Estructura

```
backend/
├── app/
│   ├── api/            # FastAPI: rutas, esquemas (DTO), tokens JWT, errores HTTP
│   ├── config/         # Lectura del archivo .env
│   ├── database/       # ConexionMySQL (pool, commit/rollback)
│   ├── models/         # Entidades: Usuario, Especie, Zona, Jornada, Arbol, Seguimiento
│   ├── repositories/   # Único lugar con SQL (patrón Repository)
│   ├── services/       # Reglas de negocio
│   ├── utils/          # Cifrado de contraseñas y validaciones
│   └── contenedor.py   # Inyección de dependencias
├── database/           # schema.sql y datos_iniciales.sql
├── scripts/            # Inicializar BD, crear administrador, verificar conexión
└── tests/              # Pruebas de servicios, de la API y de integración con MySQL

mobile/
├── App.tsx             # Raíz: proveedores + navegación
└── src/
    ├── api/            # ClienteHttp: peticiones, token, errores en español
    ├── servicios/      # AuthServicio, CatalogoServicio, ArbolServicio, JornadaServicio
    ├── contexto/       # Sesión del usuario (React Context)
    ├── pantallas/      # Una pantalla por archivo
    ├── componentes/    # Botón, campo de texto, selector, tarjetas...
    ├── navegacion/     # Pestañas y pila de pantallas, rutas tipadas
    ├── modelos/        # Tipos de datos de la API
    ├── hooks/          # useCarga: carga de datos reutilizable
    ├── tema/           # Colores y tamaños
    └── utilidades/     # Formato de fechas, GPS
```

## Requisitos

- **Python 3.10+** y **MySQL 8** (o XAMPP/MariaDB) encendido.
- **Node.js 20 LTS o superior** (para Expo).
- **Expo Go** instalado en el celular (Play Store / App Store).
- El celular y el computador conectados a la **misma red Wi-Fi**.

## Puesta en marcha en VS Code

Abra la carpeta raíz del proyecto en VS Code y acepte instalar las
extensiones recomendadas.

### 1. Backend (terminal 1)

```bash
cd backend
```

```bash
python -m venv .venv
```

Active el entorno: en Windows `.venv\Scripts\activate`, en Linux/Mac `source .venv/bin/activate`.

```bash
pip install -r requirements-dev.txt
```

Copie `backend/.env.example` como `backend/.env` y complete:

- `DB_USER` y `DB_PASSWORD`: su usuario de MySQL.
- `API_SECRET_KEY`: una clave aleatoria. Genérela con:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Cree la base de datos y el primer administrador:

```bash
python -m scripts.inicializar_bd
```

```bash
python -m scripts.crear_admin
```

Encienda la API (déjela abierta):

```bash
python -m app.api
```

Compruebe que funciona abriendo http://localhost:8000/docs en el navegador.

> **Windows:** la primera vez, el Firewall preguntará si permite a Python
> usar la red. Marque **Redes privadas** y acepte; si no, el celular no
> podrá conectarse.

### 2. App móvil (terminal 2)

```bash
cd mobile
```

```bash
npm install
```

```bash
npx expo start
```

Escanee el código QR con la cámara (iPhone) o con la app Expo Go (Android).

La app detecta sola la IP del computador y se conecta a la API en el
puerto 8000. Si la API está en otra máquina, cree `mobile/.env` a partir de
`mobile/.env.example` y escriba la dirección en `EXPO_PUBLIC_API_URL`.
Para probar en el navegador, presione `w` en la terminal de Expo.

## Pruebas y calidad

```bash
cd backend && pytest
```

```bash
cd mobile && npm run typecheck
```

## Solución de problemas

| Problema en la app | Causa probable |
| --- | --- |
| "No se pudo conectar con la API" | La API no está encendida, el celular está en otra red Wi-Fi o el firewall bloquea el puerto 8000. |
| "Debe iniciar sesión" / sesión vencida | El token venció (7 días); vuelva a iniciar sesión. |
| No aparecen botones para crear zonas o jornadas | El usuario es voluntario; use una cuenta creada con `scripts.crear_admin`. |
| Expo Go dice que el proyecto es incompatible | Actualice Expo Go. El proyecto usa el SDK 58 de Expo. |
