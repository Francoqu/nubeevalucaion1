from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def _strip_non_empty(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"El campo '{field_name}' no puede estar vacío.")
    return cleaned


class EstudianteBase(BaseModel):
    """Campos editables y obligatorios de un estudiante."""

    nombre: str = Field(..., min_length=1, max_length=150)
    correo: EmailStr
    carrera: str = Field(..., min_length=1, max_length=150)

    @field_validator("nombre")
    @classmethod
    def validate_nombre(cls, value: str) -> str:
        return _strip_non_empty(value, "nombre")

    @field_validator("carrera")
    @classmethod
    def validate_carrera(cls, value: str) -> str:
        return _strip_non_empty(value, "carrera")


class EstudianteCreate(EstudianteBase):
    """Esquema para registrar un nuevo estudiante."""

    codigo: str = Field(..., min_length=1, max_length=50)

    @field_validator("codigo")
    @classmethod
    def validate_codigo(cls, value: str) -> str:
        return _strip_non_empty(value, "codigo")


class EstudianteUpdate(EstudianteBase):
    """Esquema para actualizar los datos de un estudiante existente."""


class EstudianteResponse(EstudianteCreate):
    """Esquema de respuesta de un estudiante."""

    model_config = ConfigDict(from_attributes=True)
