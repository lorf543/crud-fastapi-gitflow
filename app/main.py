"""Aplicación CRUD de notas construida con FastAPI.

La aplicación usa SQLite como almacenamiento, Jinja2 para renderizar el HTML
en el servidor y no requiere ningún paso de compilación en el frontend.
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import crud
from .database import inicializar_base_datos

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    """Prepara la base de datos antes de atender la primera petición."""
    inicializar_base_datos()
    yield


app = FastAPI(
    title="CRUD de Notas",
    description="Aplicación de ejemplo con FastAPI, SQLite y Jinja2.",
    version="1.0.0",
    lifespan=ciclo_de_vida,
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

templates = Jinja2Templates(directory=BASE_DIR / "templates")


def _renderizar_indice(
    request: Request,
    *,
    estado: int = 200,
    error: str | None = None,
    borrador: str = "",
    editar_id: int | None = None,
    termino: str = "",
    resultados: list[dict] | None = None,
) -> HTMLResponse:
    """Renderiza la página principal con el contexto habitual."""
    items = (
        crud.listar_notas() if resultados is None else resultados
    )
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "items": items,
            "error": error,
            "borrador": borrador,
            "editar_id": editar_id,
            "termino": termino,
            "hay_busqueda": bool(termino.strip()),
        },
        status_code=estado,
    )


@app.get("/", response_class=HTMLResponse)
def inicio(request: Request, editar: int | None = None, buscar: str = "") -> HTMLResponse:
    """Renderiza la página principal, con búsqueda opcional de notas."""
    termino = buscar.strip()
    if termino:
        return _renderizar_indice(
            request,
            termino=termino,
            resultados=crud.buscar_notas(termino),
        )

    return _renderizar_indice(request, editar_id=editar)


@app.post("/notas")
def crear_nota(request: Request, texto: str = Form("")):
    """Crea una nota a partir del formulario y vuelve al listado."""
    try:
        crud.crear_nota(texto)
    except crud.TextoInvalidoError as error:
        return _renderizar_indice(request, estado=400, error=str(error), borrador=texto)

    return RedirectResponse(url="/", status_code=303)


@app.post("/notas/{nota_id}/editar")
def editar_nota(request: Request, nota_id: int, texto: str = Form("")):
    """Actualiza el texto de una nota existente."""
    try:
        actualizada = crud.actualizar_nota(nota_id, texto)
    except crud.TextoInvalidoError as error:
        return _renderizar_indice(
            request,
            estado=400,
            error=str(error),
            borrador=texto,
            editar_id=nota_id,
        )

    if actualizada is None:
        raise HTTPException(status_code=404, detail="La nota no existe.")

    return RedirectResponse(url="/", status_code=303)


@app.post("/notas/{nota_id}/eliminar")
def eliminar_nota(nota_id: int):
    """Elimina una nota y vuelve al listado."""
    if not crud.eliminar_nota(nota_id):
        raise HTTPException(status_code=404, detail="La nota no existe.")

    return RedirectResponse(url="/", status_code=303)


@app.get("/salud")
def salud() -> dict[str, str]:
    """Endpoint de verificación usado por monitoreo y pruebas."""
    return {"estado": "ok"}
