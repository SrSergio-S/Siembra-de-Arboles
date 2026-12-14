"""Paquete principal de la aplicación móvil *Siembra de Árboles*.

Arquitectura por capas (de afuera hacia adentro):

    vistas (UI)  ->  services  ->  repositories  ->  database (MySQL)
                         |               |
                         +---- models ---+

* ``config``        : lectura de la configuración (archivo ``.env``).
* ``database``      : conexión a MySQL mediante un *pool* de conexiones.
* ``models``        : entidades del dominio (clases ``dataclass``).
* ``repositories``  : acceso a datos; único lugar con SQL.
* ``services``      : reglas de negocio y validaciones.
* ``utils``         : utilidades transversales (seguridad, validaciones).
* ``contenedor``    : arma todas las dependencias (inyección de dependencias).
"""

__version__ = "0.1.0"
