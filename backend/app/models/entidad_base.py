from dataclasses import dataclass


@dataclass(kw_only=True)
class EntidadBase:
    """Clase padre de todas las entidades.

    id vale None mientras la entidad no se haya guardado en la base de datos.
    """

    id: int | None = None
