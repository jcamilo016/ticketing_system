---
applyTo: '**/*.py'
---
# Python & FastAPI – Quick Start Checklist

Guía rápida de buenas prácticas para proyectos REST API con **Python + FastAPI**.

## 1. Estilo de código
- Seguir **PEP 8** y usar `black` / `ruff`.
- Usar **type hints** en funciones y clases.
- Documentar con **docstrings**.
- Funciones pequeñas y claras (SRP).

## 2. Estructura del proyecto
- `main.py` → punto de entrada.
- `api/` → rutas.
- `models/` → Pydantic / ORM.
- `services/` → lógica de negocio.
- `tests/` → pruebas unitarias/integración.
- Configuración por **variables de entorno** (`pydantic-settings`).

## 3. FastAPI
- Endpoints organizados en **routers**.
- Usar **Pydantic models** para requests/responses.
- Manejo de errores con `HTTPException` / middleware global.
- Validar datos con `Depends`.
- Versionar API (`/api/v1/`).
- Documentar con **tags** y `summary`.

## 4. Testing
- Pruebas con **pytest**.
- Probar endpoints con `TestClient`.
- Automatizar en **CI/CD**.
- Cobertura mínima **80%**.

## 5. Despliegue
- Contenerizar con **Docker**.
- CI configurado (GitHub Actions).