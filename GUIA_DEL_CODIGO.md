# Guía del código: Siembra de Árboles

Esta guía explica **dónde está cada cosa**, **cómo viajan los datos** y
**dónde cambiar** lo más común. Para verla con formato en VS Code, abra
este archivo y presione `Ctrl + Shift + V`.

---

## 1. La idea general (para empezar la exposición)

La aplicación tiene **tres partes** que trabajan juntas:

```
┌──────────────────────┐   HTTP / JSON   ┌──────────────────────┐   SQL   ┌─────────────┐
│  📱 App móvil        │ ──────────────▶ │  🐍 API en Python    │ ──────▶ │ 🗄️ MySQL    │
│  carpeta mobile/     │ ◀────────────── │  carpeta backend/    │ ◀────── │  6 tablas   │
│  Expo + TypeScript   │                 │  FastAPI + POO       │         │             │
└──────────────────────┘                 └──────────────────────┘         └─────────────┘
   Lo que ve el usuario                     Reglas y seguridad             Donde se guarda
```

- **La app (mobile/)** solo muestra pantallas y envía lo que el usuario escribe.
- **La API (backend/)** valida los datos, aplica las reglas del negocio y
  es la ÚNICA que habla con la base de datos.
- **MySQL** guarda la información.

**¿Por qué el celular no se conecta directo a MySQL?** Porque la app
tendría que llevar adentro la contraseña de la base de datos, y cualquiera
podría sacarla. Así lo hacen las aplicaciones reales.

---

## 2. Mapa de carpetas

### Backend (Python): `backend/`

El backend está organizado **por capas**. Cada capa tiene una sola
responsabilidad y solo habla con la capa de abajo:

```
api/            ← 1. Recibe las peticiones del celular (rutas HTTP)
  │
services/       ← 2. Reglas del negocio ("no se puede sembrar en fecha futura")
  │
repositories/   ← 3. Consultas SQL (el ÚNICO lugar con SQL)
  │
database/       ← 4. Conexión a MySQL

models/         ← Las clases del dominio; las usan todas las capas
```

| Carpeta / archivo | Qué contiene | Ábralo para explicar... |
|---|---|---|
| `app/models/` | Clases `Usuario`, `Especie`, `Zona`, `Jornada`, `Arbol`, `Seguimiento` y los `Enum` de rol y estado | **Las clases del proyecto** (POO) |
| `app/models/entidad_base.py` | Clase padre de todas las entidades (atributo `id`) | **Herencia** |
| `app/repositories/repositorio_base.py` | Clase abstracta con el CRUD genérico | **Abstracción, herencia y genéricos** |
| `app/repositories/*_repository.py` | Un repositorio por tabla | **Polimorfismo** (cada uno implementa `_a_modelo` a su manera) |
| `app/services/` | `AuthService`, `CatalogoService`, `JornadaService`, `ArbolService` | **Reglas del negocio** |
| `app/database/conexion.py` | Clase `ConexionMySQL` con *pool* de conexiones | **Cómo se conecta a MySQL** |
| `app/api/` | FastAPI: rutas, esquemas, tokens y errores | **Cómo se comunica con el celular** |
| `app/utils/seguridad.py` | Cifrado de contraseñas (PBKDF2) | **Seguridad** |
| `app/utils/validaciones.py` | Clase `Validador` (correo, contraseña, coordenadas...) | **Validaciones** |
| `app/exceptions.py` | Errores propios (`ErrorValidacion`, `ErrorDuplicado`...) | **Manejo de errores** |
| `app/contenedor.py` | Crea todos los objetos y los conecta | **Inyección de dependencias** |
| `app/config/settings.py` | Lee el archivo `.env` | **Configuración sin contraseñas en el código** |
| `database/schema.sql` | Creación de las 6 tablas | **El modelo de datos** |
| `database/datos_iniciales.sql` | Las 5 especies de ejemplo | Datos de arranque |
| `scripts/` | Inicializar la BD, crear administrador, verificar conexión | Herramientas |
| `tests/` | Pruebas automáticas (`pytest`) | **Calidad del código** |

### App móvil (TypeScript): `mobile/`

| Carpeta / archivo | Qué contiene |
|---|---|
| `App.tsx` | Punto de entrada: arma la sesión y la navegación |
| `src/pantallas/` | **Una pantalla por archivo** (Login, Inicio, Zonas, Sembrar...) |
| `src/componentes/` | Piezas reutilizables: `Boton`, `CampoTexto`, `Selector`, tarjetas |
| `src/navegacion/Navegacion.tsx` | Pestañas inferiores y orden de las pantallas |
| `src/api/ClienteHttp.ts` | Clase que hace TODAS las peticiones a la API |
| `src/servicios/` | Clases `AuthServicio`, `ArbolServicio`, etc. (una por tema) |
| `src/contexto/SesionContexto.tsx` | Guarda quién inició sesión, para toda la app |
| `src/modelos/tipos.ts` | Forma de los datos (igual a la de la API) |
| `src/tema/tema.ts` | **Colores**, tamaños y nombres de los estados |
| `src/hooks/useCarga.ts` | Lógica reutilizable para cargar datos con "cargando" y "error" |
| `src/utilidades/` | Formato de fechas y lectura del GPS |
| `src/config/entorno.ts` | Cómo la app encuentra la IP de la API |
| `app.json` | Nombre de la app, ícono y permisos |

---

## 3. Las pantallas y su archivo

| Pantalla en el celular | Archivo |
|---|---|
| Iniciar sesión | `mobile/src/pantallas/LoginPantalla.tsx` |
| Crear cuenta | `mobile/src/pantallas/RegistroPantalla.tsx` |
| Inicio (estadísticas) | `mobile/src/pantallas/InicioPantalla.tsx` |
| Zonas | `mobile/src/pantallas/ZonasPantalla.tsx` |
| Árboles de una zona | `mobile/src/pantallas/ArbolesZonaPantalla.tsx` |
| Detalle y seguimiento del árbol | `mobile/src/pantallas/ArbolDetallePantalla.tsx` |
| Sembrar árbol | `mobile/src/pantallas/SembrarPantalla.tsx` |
| Jornadas | `mobile/src/pantallas/JornadasPantalla.tsx` |
| Nueva zona (admin) | `mobile/src/pantallas/NuevaZonaPantalla.tsx` |
| Nueva jornada (admin) | `mobile/src/pantallas/NuevaJornadaPantalla.tsx` |
| Perfil / cerrar sesión | `mobile/src/pantallas/PerfilPantalla.tsx` |

---

## 4. Recorrido completo: ¿qué pasa al "Sembrar un árbol"?

Este es el mejor ejemplo para la exposición, porque **pasa por todas las
capas**. Abra los archivos en este orden:

| Paso | Dónde | Qué pasa |
|---|---|---|
| 1 | `mobile/src/pantallas/SembrarPantalla.tsx`, función `guardar()` | El usuario elige especie y zona y toca **Registrar árbol** |
| 2 | `mobile/src/servicios/ArbolServicio.ts`, método `sembrar()` | Prepara la petición `POST /arboles` |
| 3 | `mobile/src/api/ClienteHttp.ts`, método `solicitar()` | Envía el JSON con el token de sesión |
| 4 | `backend/app/api/rutas/arboles.py`, función `sembrar()` | FastAPI recibe la petición |
| 5 | `backend/app/api/dependencias.py` | Verifica el token y obtiene el usuario |
| 6 | `backend/app/api/esquemas.py`, clase `ArbolEntrada` | Valida que los tipos de datos sean correctos |
| 7 | `backend/app/services/arbol_service.py`, método `sembrar()` | **Reglas**: la especie y la zona existen, la fecha no es futura, las coordenadas son válidas |
| 8 | `backend/app/models/arbol.py` | Se crea el objeto `Arbol` |
| 9 | `backend/app/repositories/repositorio_base.py`, método `insertar()` | Arma el `INSERT INTO arboles ...` |
| 10 | `backend/app/database/conexion.py`, método `cursor()` | Ejecuta en MySQL y hace `COMMIT` |
| 11 | De vuelta | La API responde con el árbol creado y la app abre su detalle |

Si algo falla (por ejemplo, la especie no existe), el servicio lanza
`ErrorNoEncontrado`. `backend/app/api/errores.py` lo convierte en un
error 404 con un mensaje en español, y la app lo muestra en rojo.

---

## 5. Conceptos de POO y dónde mostrarlos

| Concepto | Ejemplo en el proyecto |
|---|---|
| **Clase y objeto** | `class Arbol` en `models/arbol.py`; cada árbol sembrado es un objeto |
| **Herencia** | `Usuario`, `Arbol`... heredan de `EntidadBase`. `UsuarioRepository` hereda de `RepositorioBase`. Todos los errores heredan de `SiembraError` |
| **Abstracción** | `RepositorioBase` es abstracta (`ABC`); obliga a implementar `_a_modelo` y `_a_fila` con `@abstractmethod` |
| **Polimorfismo** | Cada repositorio implementa `_a_modelo` distinto, pero `RepositorioBase.insertar()` funciona igual para todos. En las pruebas, los repositorios falsos (`tests/fakes.py`) reemplazan a los reales sin cambiar los servicios |
| **Encapsulamiento** | Atributos privados con `_` (`self._usuarios`, `self._conexion`). El hash de la contraseña no se muestra (`field(repr=False)`) ni sale por la API (`UsuarioSalida`) |
| **Composición** | `ArbolService` *tiene* repositorios; `Contenedor` *tiene* todos los servicios |
| **Enumeraciones** | `Rol` y `EstadoArbol` en `models/enums.py` |
| **Propiedades** | `@property es_admin` en `Usuario`, `esta_vivo` en `Arbol` |
| **Métodos de clase / estáticos** | `ConfiguracionBD.desde_entorno()` (`@classmethod`), `Validador.correo()` |
| **POO en la app** | Clases `ClienteHttp`, `AuthServicio`, `ArbolServicio`; `ErrorApi extends Error` (herencia en TypeScript) |

### Buenas prácticas y patrones aplicados

| Práctica / patrón | Dónde |
|---|---|
| **Arquitectura por capas** | `api → services → repositories → database` |
| **Patrón Repository** | `backend/app/repositories/` |
| **Inyección de dependencias** | `backend/app/contenedor.py` y `mobile/src/servicios/index.ts` |
| **Patrón Factory** | `crear_app()` en `backend/app/api/main.py` |
| **Un solo propósito por clase** (principio de responsabilidad única) | Cada servicio, repositorio y pantalla hace una sola cosa |
| **Sin inyección SQL** | Valores enviados como parámetros (`%s`), nunca pegados al texto SQL |
| **Contraseñas cifradas** | `backend/app/utils/seguridad.py` (PBKDF2 con sal) |
| **Sesiones con token** | `backend/app/api/tokens.py` (JWT que vence en 7 días) |
| **Transacciones** | `SeguimientoRepository.registrar_y_actualizar_arbol()`: guarda el seguimiento y cambia el estado del árbol, o no hace ninguna de las dos |
| **Secretos fuera del código** | Archivo `.env` (no se sube a GitHub) |
| **Pruebas automáticas** | `backend/tests/` (ejecutar `pytest`) |
| **Documentación** | *Docstrings* en cada clase y método, *type hints* en todo el código |

---

## 6. ¿Dónde cambio...?

| Quiero cambiar... | Archivo(s) |
|---|---|
| Los **colores** de la app | `mobile/src/tema/tema.ts` |
| El **nombre** o el **ícono** de la app | `mobile/app.json` y las imágenes de `mobile/assets/` |
| Un **texto** o el diseño de una pantalla | El archivo de esa pantalla en `mobile/src/pantallas/` (tabla de la sección 3) |
| Las **pestañas** de abajo (orden, íconos, nombres) | `mobile/src/navegacion/Navegacion.tsx` |
| Los **nombres o colores de los estados** del árbol | `ESTADOS` en `mobile/src/tema/tema.ts` |
| Las **especies** que vienen por defecto | `backend/database/datos_iniciales.sql` |
| Las **reglas de la contraseña** | `contrasena()` en `backend/app/utils/validaciones.py` |
| Una **regla del negocio** (ej. "solo admin programa jornadas") | El servicio en `backend/app/services/` |
| Quién puede **crear zonas o especies** | `AdminActual` en `backend/app/api/rutas/catalogo.py` |
| Los **mensajes de error** | El servicio que lanza el error (`raise ErrorValidacion("...")`) |
| La **duración de la sesión** | `API_TOKEN_MINUTES` en `backend/.env` |
| Los **datos de conexión a MySQL** | `backend/.env` |

### Ejemplo: agregar un campo nuevo (ej. "riego necesario" en especies)

Un campo nuevo pasa por todas las capas, en este orden:

1. **Tabla**: agregar la columna en `backend/database/schema.sql` (y en la
   base existente con `ALTER TABLE especies ADD COLUMN ...`).
2. **Modelo**: agregar el atributo en `backend/app/models/especie.py`.
3. **Repositorio**: agregarlo en `COLUMNAS`, `_a_modelo` y `_a_fila` de
   `backend/app/repositories/especie_repository.py`.
4. **Servicio**: recibirlo y validarlo en `crear_especie()` de `catalogo_service.py`.
5. **API**: agregarlo en `EspecieEntrada` y `EspecieSalida` de `backend/app/api/esquemas.py`.
6. **App**: agregarlo en la interfaz `Especie` de `mobile/src/modelos/tipos.ts`
   y mostrarlo en la pantalla que corresponda.

---

## 7. Cómo ver y probar todo

| Qué | Cómo |
|---|---|
| **Los datos de MySQL** | En XAMPP encienda **Apache** y **MySQL**, abra http://localhost/phpmyadmin y entre a la base `siembra_arboles` |
| **Todas las rutas de la API** (y probarlas) | Con la API encendida, abra http://localhost:8000/docs. Use **Authorize** con el token que devuelve `/auth/login` |
| **Los cambios en la app** | Al guardar un archivo de `mobile/`, el celular se actualiza solo. Si no, agite el celular y toque **Reload** |
| **Los cambios en la API** | Al guardar un archivo de `backend/`, la API se reinicia sola |
| **Las pruebas automáticas** | En la terminal, dentro de `backend/`: `pytest` |
| **Errores de la API** | En la terminal donde corre `python -m app.api` |

### Endpoints de la API

| Método | Ruta | Para qué | Quién |
|---|---|---|---|
| POST | `/auth/registro` | Crear cuenta de voluntario | Cualquiera |
| POST | `/auth/login` | Iniciar sesión (devuelve el token) | Cualquiera |
| GET | `/auth/yo` | Datos del usuario actual | Con sesión |
| GET / POST | `/especies` | Listar / crear especies | Listar: con sesión. Crear: admin |
| GET / POST | `/zonas` | Listar / crear zonas | Listar: con sesión. Crear: admin |
| GET | `/zonas/{id}/arboles` | Árboles de una zona | Con sesión |
| POST | `/arboles` | Sembrar un árbol | Con sesión |
| GET | `/arboles/{id}` | Detalle de un árbol | Con sesión |
| GET / POST | `/arboles/{id}/seguimientos` | Historial / nuevo seguimiento | Con sesión |
| GET / POST | `/jornadas` | Próximas jornadas / programar una | Listar: con sesión. Programar: admin |
| GET | `/estadisticas` | Totales y tasa de supervivencia | Con sesión |
| GET | `/salud` | Comprobar que la API está encendida | Cualquiera |

---

## 8. Modelo de datos (6 tablas)

```
usuarios ──┬──< jornadas >── zonas
           │                   │
           ├──< arboles >──────┤
           │       │    └── especies
           │       │
           └──< seguimientos
```

- **usuarios**: administradores y voluntarios (contraseña cifrada).
- **especies**: catálogo de árboles (ceiba, cedro...).
- **zonas**: lugares de siembra.
- **jornadas**: eventos de siembra en una zona y fecha.
- **arboles**: cada árbol sembrado (especie, zona, GPS, estado actual).
- **seguimientos**: cada visita de control a un árbol (estado, altura, observaciones).

`>` y `<` indican "uno a muchos": por ejemplo, una zona tiene muchos árboles.
