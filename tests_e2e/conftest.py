"""Configuración de las pruebas end-to-end (E2E) con Selenium.

- Arranca la aplicación FastAPI (uvicorn) en un proceso separado.
- Abre Chrome en modo headless una sola vez por sesión.
- Aísla cada prueba con una base de datos SQLite temporal.
- Toma una captura automática de cada escenario y la adjunta al reporte
  HTML generado por pytest-html (la evidencia de la automatización).
"""

import base64
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest
from pytest_html import extras

RAIZ = Path(__file__).resolve().parents[1]
REPORTES = RAIZ / "reports"
CAPTURAS = REPORTES / "screenshots"
PUERTO = 8099
BASE_URL = f"http://127.0.0.1:{PUERTO}"


# ---------------------------------------------------------------------------
# Servidor de la aplicación bajo prueba
# ---------------------------------------------------------------------------
def _esperar_servidor(url: str, timeout: float = 30.0) -> bool:
    limite = time.time() + timeout
    while time.time() < limite:
        try:
            with urllib.request.urlopen(url, timeout=2) as respuesta:
                if respuesta.status == 200:
                    return True
        except Exception:
            time.sleep(0.3)
    return False


@pytest.fixture(scope="session")
def base_url():
    """Levanta uvicorn con una BD temporal y lo detiene al terminar."""
    CAPTURAS.mkdir(parents=True, exist_ok=True)

    entorno = os.environ.copy()
    entorno["CRUD_DB_PATH"] = str(REPORTES / "e2e.db")

    proceso = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(PUERTO)],
        cwd=str(RAIZ),
        env=entorno,
        stdout=subprocess.DEVNULL,  # nunca PIPE: se llenaría y bloquearía
        stderr=subprocess.DEVNULL,
    )
    try:
        if not _esperar_servidor(BASE_URL + "/salud"):
            raise RuntimeError(f"La aplicación no arrancó en {BASE_URL}")
        yield BASE_URL
    finally:
        proceso.terminate()
        try:
            proceso.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proceso.kill()


# ---------------------------------------------------------------------------
# Navegador
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session")
def driver(base_url):
    from selenium import webdriver

    opciones = webdriver.ChromeOptions()
    opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1400,1000")
    opciones.add_argument("--disable-gpu")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")

    navegador = webdriver.Chrome(options=opciones)
    navegador.implicitly_wait(5)
    yield navegador
    navegador.quit()


# ---------------------------------------------------------------------------
# Aislamiento: limpia la base de datos antes de cada escenario
# ---------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def aplicacion_limpia(base_url):
    """Vacía la tabla de notas entre escenarios sin tocar el servidor.

    Se conecta directamente al SQLite que usa la aplicación y borra los
    registros, de modo que cada prueba parte del mismo estado inicial.
    """
    import sqlite3

    db = REPORTES / "e2e.db"
    conexion = sqlite3.connect(db)
    try:
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS notas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                texto TEXT NOT NULL,
                creado_en TEXT NOT NULL,
                actualizado_en TEXT NOT NULL
            )
            """
        )
        conexion.execute("DELETE FROM notas")
        conexion.execute("DELETE FROM sqlite_sequence WHERE name = 'notas'")
        conexion.commit()
    finally:
        conexion.close()
    yield


# ---------------------------------------------------------------------------
# Captura automática de cada escenario + adjunto al reporte HTML
# ---------------------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    funcargs = getattr(item, "funcargs", None) or {}
    navegador = funcargs.get("driver")
    if navegador is None:
        return

    try:
        captura_b64 = navegador.get_screenshot_as_base64()
    except Exception:
        return

    nombre = re.sub(r"[^A-Za-z0-9_.-]+", "_", item.nodeid)
    nombre = nombre[:150] + ".png"
    (CAPTURAS / nombre).write_bytes(base64.b64decode(captura_b64))

    report.extras = getattr(report, "extras", [])
    report.extras.append(extras.png(captura_b64, name="Captura del escenario"))
