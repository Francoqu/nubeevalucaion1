from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Estudiante(Base):
    """Modelo ORM para la tabla de estudiantes."""

    __tablename__ = "estudiantes"

    codigo: Mapped[str] = mapped_column(Text, primary_key=True, nullable=False)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    correo: Mapped[str] = mapped_column(Text, nullable=False)
    carrera: Mapped[str] = mapped_column(Text, nullable=False)
