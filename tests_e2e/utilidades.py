"""Auxiliares reutilizables por los escenarios E2E."""

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

TIEMPO_ESPERA = 10


def esperar(driver, condicion, tiempo: int = TIEMPO_ESPERA):
    """Espera explícita hasta que se cumpla la condición indicada."""
    return WebDriverWait(driver, tiempo).until(condicion)


def clic(driver, elemento) -> None:
    """Hace clic y espera a que la página termine de navegar.

    Tras el envío del formulario FastAPI responde con una redirección 303;
    sin esta espera el elemento anterior queda obsoleto
    (StaleElementReferenceException) y las siguientes acciones fallan.
    """
    elemento.click()
    try:
        esperar(driver, EC.staleness_of(elemento))
    except TimeoutException:
        pass  # la página se re-renderizó sin cambiar de documento


def abrir_index(driver, base_url: str) -> None:
    """Navega a la página principal de la aplicación."""
    driver.get(base_url + "/")
    esperar(driver, EC.presence_of_element_located((By.ID, "texto")))


def escribir_nota(driver, texto: str) -> None:
    """Completa el formulario de alta y lo envía."""
    campo = driver.find_element(By.ID, "texto")
    campo.clear()
    campo.send_keys(texto)
    clic(driver, driver.find_element(By.CSS_SELECTOR, ".formulario button"))
    esperar(driver, EC.presence_of_element_located((By.ID, "texto")))


def buscar(driver, termino: str) -> None:
    """Completa el campo de búsqueda y lo envía."""
    campo = driver.find_element(By.ID, "buscar")
    campo.clear()
    campo.send_keys(termino)
    clic(driver, driver.find_element(By.CSS_SELECTOR, ".form-busqueda button"))
    esperar(driver, EC.presence_of_element_located((By.ID, "buscar")))


def textos_visibles(driver) -> list[str]:
    """Devuelve el texto de cada nota listada en la página."""
    elementos = driver.find_elements(By.CSS_SELECTOR, ".item .texto")
    return [elemento.text for elemento in elementos]


def contador_notas(driver) -> str:
    """Devuelve el encabezado del listado en minúsculas.

    El CSS del proyecto aplica ``text-transform: uppercase``, por lo que
    Selenium devuelve el texto ya transformado; normalizarlo evita
    comparaciones frágiles.
    """
    encabezado = driver.find_element(By.CSS_SELECTOR, ".barra-busqueda h2")
    return encabezado.text.lower()


def espera_texto_visible(driver, texto: str, tiempo: int = TIEMPO_ESPERA):
    """Espera a que un texto concreto aparezca en el listado."""
    return esperar(
        driver,
        EC.text_to_be_present_in_element((By.CSS_SELECTOR, ".lista"), texto),
        tiempo,
    )
