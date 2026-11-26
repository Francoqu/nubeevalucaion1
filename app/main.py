from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Estudiante
from app.schemas import EstudianteCreate, EstudianteResponse, EstudianteUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Inicializa las tablas en PostgreSQL al arrancar la aplicación."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="API REST de Estudiantes",
    description="CRUD de estudiantes con FastAPI, SQLAlchemy y PostgreSQL 16.",
    version="1.0.0",
    lifespan=lifespan,
)


def _get_estudiante_or_404(db: Session, codigo: str) -> Estudiante:
    estudiante = db.get(Estudiante, codigo)
    if estudiante is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Estudiante con código '{codigo}' no encontrado.",
        )
    return estudiante


@app.get("/health", tags=["Salud"])
def health_check() -> dict[str, str]:
    """Verifica que la API está en ejecución."""
    return {"status": "ok"}


@app.post(
    "/estudiantes",
    response_model=EstudianteResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Estudiantes"],
)
def crear_estudiante(
    payload: EstudianteCreate,
    db: Session = Depends(get_db),
) -> Estudiante:
    """Registra un nuevo estudiante o devuelve 409 si el código ya existe."""
    existente = db.get(Estudiante, payload.codigo)
    if existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un estudiante con el código '{payload.codigo}'.",
        )

    estudiante = Estudiante(
        codigo=payload.codigo,
        nombre=payload.nombre,
        correo=str(payload.correo),
        carrera=payload.carrera,
    )
    db.add(estudiante)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un estudiante con el código '{payload.codigo}'.",
        ) from exc

    db.refresh(estudiante)
    return estudiante


@app.get(
    "/estudiantes",
    response_model=list[EstudianteResponse],
    tags=["Estudiantes"],
)
def listar_estudiantes(db: Session = Depends(get_db)) -> list[Estudiante]:
    """Lista todos los estudiantes registrados ordenados por código."""
    stmt = select(Estudiante).order_by(Estudiante.codigo)
    return list(db.scalars(stmt).all())


@app.get(
    "/estudiantes/{codigo}",
    response_model=EstudianteResponse,
    tags=["Estudiantes"],
)
def obtener_estudiante(
    codigo: str,
    db: Session = Depends(get_db),
) -> Estudiante:
    """Consulta un estudiante por su código."""
    return _get_estudiante_or_404(db, codigo)


@app.put(
    "/estudiantes/{codigo}",
    response_model=EstudianteResponse,
    tags=["Estudiantes"],
)
def actualizar_estudiante(
    codigo: str,
    payload: EstudianteUpdate,
    db: Session = Depends(get_db),
) -> Estudiante:
    """Actualiza los datos de un estudiante existente."""
    estudiante = _get_estudiante_or_404(db, codigo)
    estudiante.nombre = payload.nombre
    estudiante.correo = str(payload.correo)
    estudiante.carrera = payload.carrera

    db.commit()
    db.refresh(estudiante)
    return estudiante


@app.delete(
    "/estudiantes/{codigo}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Estudiantes"],
)
def eliminar_estudiante(
    codigo: str,
    db: Session = Depends(get_db),
) -> Response:
    """Elimina un estudiante por su código."""
    estudiante = _get_estudiante_or_404(db, codigo)
    db.delete(estudiante)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
