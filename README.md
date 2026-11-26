# API REST de Estudiantes (FastAPI + PostgreSQL 16 + Docker)

API REST para gestionar estudiantes mediante operaciones CRUD, contenerizada con Docker Compose y lista para ejecutarse en local o desplegarse en una instancia **AWS EC2 (Ubuntu)**.

## Estructura del proyecto

```text
.
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── test_crud.sh
└── README.md
```

## Requisitos previos

- Docker y Docker Compose v2 (`docker compose`).

## Ejecución local

1. Copiar el archivo de variables de entorno:

```bash
cp .env.example .env
```

2. Construir y levantar los contenedores:

```bash
docker compose up --build
```

3. La API estará disponible en:
   - API base: `http://localhost:8000`
   - Documentación interactiva (Swagger UI): `http://localhost:8000/docs`
   - Verificación de estado: `http://localhost:8000/health`

## Endpoints disponibles

| Método | Ruta | Descripción | Códigos principales |
| --- | --- | --- | --- |
| `POST` | `/estudiantes` | Registrar un estudiante | `201`, `409` (código repetido), `422` (validación) |
| `GET` | `/estudiantes` | Listar todos los estudiantes | `200` |
| `GET` | `/estudiantes/{codigo}` | Consultar un estudiante por código | `200`, `404` |
| `PUT` | `/estudiantes/{codigo}` | Actualizar datos del estudiante | `200`, `404`, `422` |
| `DELETE` | `/estudiantes/{codigo}` | Eliminar un estudiante | `204`, `404` |

## Pruebas automáticas con `curl`

Con los servicios en ejecución, ejecuta:

```bash
chmod +x test_crud.sh
./test_crud.sh http://localhost:8000
```

## Despliegue en AWS EC2 (Ubuntu)

1. En la consola de AWS EC2, abre el puerto **8000 (TCP)** en el *Security Group* de la instancia (y el puerto 22 para SSH).
2. Instala Docker y el plugin de Docker Compose en Ubuntu:

```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2 git
sudo usermod -aG docker "$USER"
newgrp docker
```

3. Clona el repositorio, crea `.env` con credenciales seguras y levanta en segundo plano:

```bash
cp .env.example .env
nano .env
docker compose up -d --build
```

4. Verifica desde fuera con la IP pública de tu instancia:

```bash
./test_crud.sh http://<IP_PUBLICA_EC2>:8000
```
