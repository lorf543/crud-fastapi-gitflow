# CRUD de Notas — FastAPI + SQLite + Jinja2

Proyecto de práctica que implementa un CRUD completo (crear, leer, actualizar y
eliminar) sobre una entidad simple: **notas de texto**.

La interfaz es un único formulario y un listado de textos que se actualiza con
cada operación. No hay JavaScript de framework ni paso de compilación: el HTML
se renderiza en el servidor con Jinja2.

## Tecnologías

| Componente | Uso |
| --- | --- |
| [FastAPI](https://fastapi.tiangolo.com/) | Framework web y enrutamiento |
| [SQLite](https://www.sqlite.org/) | Persistencia de datos (librería estándar) |
| [Jinja2](https://jinja.palletsprojects.com/) | Plantillas HTML |
| [Uvicorn](https://www.uvicorn.org/) | Servidor ASGI |
| [pytest](https://docs.pytest.org/) | Pruebas automatizadas |

## Modelo de datos

La aplicación trabaja con una única tabla, `notas`:

| Columna | Tipo | Descripción |
| --- | --- | --- |
| `id` | `INTEGER` | Clave primaria autoincremental |
| `texto` | `TEXT` | Contenido de la nota (obligatorio, máximo 280 caracteres) |
| `creado_en` | `TEXT` | Fecha de creación en formato ISO 8601 (UTC) |
| `actualizado_en` | `TEXT` | Fecha de la última modificación (UTC) |

El archivo de la base de datos se crea automáticamente en `data/crud.db` la
primera vez que se inicia la aplicación. Esa ruta se puede cambiar con la
variable de entorno `CRUD_DB_PATH`.

## Requisitos

- Python 3.10 o superior

## Instalación

```bash
git clone https://github.com/lorf543/crud-fastapi-gitflow.git
cd crud-fastapi-gitflow

python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## Ejecución

```bash
uvicorn app.main:app --reload
```

La aplicación queda disponible en <http://127.0.0.1:8000> y la documentación
interactiva de la API en <http://127.0.0.1:8000/docs>.

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| GET | `/` | Página principal con el formulario y el listado |
| GET | `/?buscar=texto` | Filtra el listado por coincidencia parcial |
| POST | `/notas` | Crea una nota con el texto enviado en el formulario |
| POST | `/notas/{id}/editar` | Actualiza el texto de una nota existente |
| POST | `/notas/{id}/eliminar` | Elimina una nota existente |
| GET | `/salud` | Verificación de estado del servicio |

## Pruebas

El proyecto tiene dos niveles de pruebas automatizadas:

### 1. Unitarias y de integración (pytest)

```bash
pip install -r requirements-dev.txt
pytest                    # 38 pruebas: capa de negocio + rutas HTTP
pytest --cov=app          # cobertura de código (96% actual)
```

### 2. End-to-end con Selenium (E2E)

```bash
pytest tests_e2e                                        # 18 escenarios en Chrome headless
pytest tests_e2e --html=reports/reporte_e2e.html --self-contained-html
```

Estas pruebas:

1. Arrancan la aplicación con **uvicorn** en un puerto dedicado (8099).
2. Ejecutan los escenarios en **Chrome headless** sobre la interfaz real.
3. Generan una **captura automática de cada escenario** en
   `reports/screenshots/`.
4. Generan el **reporte HTML** con las capturas embebidas en
   `reports/reporte_e2e.html`.

Los archivos de `reports/` (capturas, reporte y cobertura) son la evidencia
de la automatización ejecutada.

### Cobertura por escenarios

| Historia | Archivo E2E | Escenarios |
| --- | --- | --- |
| HU-01 Crear nota | `tests_e2e/test_hu01_crear_nota.py` | 5 (feliz + negativos + límite) |
| HU-02 Editar nota | `tests_e2e/test_hu02_editar_nota.py` | 4 (feliz + negativos) |
| HU-03 Eliminar nota | `tests_e2e/test_hu03_eliminar_nota.py` | 3 (feliz + negativos) |
| HU-06 Buscar notas | `tests_e2e/test_hu06_buscar_notas.py` | 6 (feliz + negativos + límites) |

## Estructura del proyecto

```
crud-fastapi-gitflow/
├── app/
│   ├── main.py            # Aplicación FastAPI y rutas
│   ├── crud.py            # Reglas de negocio y búsqueda
│   ├── templates/         # Plantillas Jinja2
│   └── static/            # Hoja de estilos
├── tests/                 # Pruebas unitarias y de integración (pytest)
├── tests_e2e/             # Pruebas end-to-end (Selenium + Chrome headless)
│   ├── conftest.py        # Servidor, navegador y capturas automáticas
│   └── utilidades.py      # Auxiliares compartidos por los escenarios
├── reports/               # Evidencia: capturas, reporte HTML y cobertura
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

## Flujo de trabajo con Git

El repositorio sigue una adaptación de Git Flow con tres ramas de integración:

- `main`: versión estable y publicada.
- `qa`: validación previa a producción.
- `dev`: integración del trabajo diario.

Cada funcionalidad se desarrolla en una rama `feature/*` y se integra mediante
Pull Requests en el orden `feature → dev → qa → main`.

## Autor

Eduardo Alberto Sanchez Lebron ([@lorf543](https://github.com/lorf543))
