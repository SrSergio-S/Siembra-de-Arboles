# Siembra de Árboles 🌳

Aplicación móvil en Python para registrar árboles sembrados, organizar
jornadas de siembra y hacer seguimiento a su crecimiento. Usa MySQL como
base de datos.

> **Estado:** ya están el *backend* de la app (conexión, modelos,
> repositorios, servicios y pruebas) y la base de datos. Falta la capa
> de pantallas (interfaz móvil).

## Arquitectura (POO por capas)

```
Pantallas (UI)  →  services  →  repositories  →  MySQL
                        ↘          ↙
                          models
```

| Carpeta              | Responsabilidad                                                     |
| -------------------- | ------------------------------------------------------------------- |
| `app/config/`        | Lee la configuración del archivo `.env`.                            |
| `app/database/`      | `ConexionMySQL`: *pool* de conexiones, commit/rollback automático.  |
| `app/models/`        | Entidades (`Usuario`, `Especie`, `Zona`, `Jornada`, `Arbol`, `Seguimiento`). |
| `app/repositories/`  | Único lugar con SQL. `RepositorioBase` implementa el CRUD genérico. |
| `app/services/`      | Reglas de negocio y validaciones que usa la interfaz.               |
| `app/utils/`         | Cifrado de contraseñas y validaciones reutilizables.                |
| `app/contenedor.py`  | Crea y conecta todos los objetos (inyección de dependencias).       |
| `database/`          | Scripts SQL: `schema.sql` (tablas) y `datos_iniciales.sql`.         |
| `scripts/`           | Inicializar la base de datos y verificar la conexión.               |
| `tests/`             | Pruebas unitarias (sin MySQL) y de integración (con MySQL).         |

Buenas prácticas aplicadas: principio de responsabilidad única, patrón
*Repository*, inyección de dependencias, consultas parametrizadas (sin
inyección SQL), contraseñas con hash PBKDF2, transacciones, excepciones
propias, *type hints*, *docstrings* y pruebas automáticas.

### Modelo de datos

- **usuarios**: administradores y voluntarios.
- **especies**: catálogo de especies de árboles.
- **zonas**: lugares de siembra.
- **jornadas**: eventos de siembra (zona, fecha y responsable).
- **arboles**: cada árbol sembrado (especie, zona, ubicación GPS y estado).
- **seguimientos**: visitas de control (estado, altura y observaciones).

## Puesta en marcha en Visual Studio Code

Requisitos: Python 3.10 o superior y MySQL 8 (o XAMPP/MariaDB) encendido.

1. Abra la carpeta del proyecto en VS Code y acepte instalar las
   extensiones recomendadas.
2. Cree y active un entorno virtual en la terminal de VS Code:

   ```bash
   python -m venv .venv
   ```

   Windows: `.venv\Scripts\activate` · Linux/Mac: `source .venv/bin/activate`

3. Instale las dependencias:

   ```bash
   pip install -r requirements-dev.txt
   ```

4. Copie `.env.example` como `.env` y escriba su usuario y contraseña de MySQL.
5. Cree la base de datos y las tablas:

   ```bash
   python -m scripts.inicializar_bd
   ```

6. Verifique la conexión (debe listar 5 especies):

   ```bash
   python -m scripts.verificar_conexion
   ```

Los pasos 5 y 6 también están en el menú **Ejecutar y depurar** (F5) de VS Code.

## Pruebas

```bash
pytest
```

Las pruebas de integración (`tests/test_integracion_mysql.py`) usan la
base configurada en `.env` y se omiten solas si MySQL no responde.

## Uso desde la interfaz

```python
from app.contenedor import Contenedor
from app.models import EstadoArbol

app = Contenedor.desde_entorno()
usuario = app.auth.iniciar_sesion("ana@ejemplo.com", "clave1234")
arbol = app.arboles.sembrar(usuario, especie_id=1, zona_id=1, latitud=6.25, longitud=-75.56)
app.arboles.registrar_seguimiento(usuario, arbol.id, EstadoArbol.CRECIENDO, altura_cm=40)
print(app.arboles.tasa_supervivencia())
```
