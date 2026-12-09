"""HU-02 · Editar una nota existente."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from utilidades import (
    abrir_index,
    clic,
    esperar,
    escribir_nota,
    textos_visibles,
)


def _editar_primera_nota(driver, nuevo_texto: str) -> None:
    clic(driver, driver.find_element(By.CSS_SELECTOR, ".item .acciones a"))
    esperar(driver, EC.presence_of_element_located((By.CSS_SELECTOR, ".form-edicion")))
    campo = driver.find_element(By.CSS_SELECTOR, ".form-edicion input")
    campo.clear()
    campo.send_keys(nuevo_texto)
    clic(driver, driver.find_element(By.CSS_SELECTOR, ".form-edicion button"))
    esperar(driver, EC.presence_of_element_located((By.ID, "texto")))


def test_editar_nota_actualiza_el_listado(driver, base_url):
    """Camino feliz: la nota editada se muestra con el nuevo texto."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Texto viejo")

    _editar_primera_nota(driver, "Texto nuevo")

    textos = textos_visibles(driver)
    assert "Texto nuevo" in textos
    assert "Texto viejo" not in textos


def test_editar_nota_muestra_el_texto_actual_al_abrir(driver, base_url):
    """El formulario de edición carga con el texto vigente de la nota."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Contenido original")

    clic(driver, driver.find_element(By.CSS_SELECTOR, ".item .acciones a"))
    esperar(driver, EC.presence_of_element_located((By.CSS_SELECTOR, ".form-edicion")))

    campo = driver.find_element(By.CSS_SELECTOR, ".form-edicion input")
    assert campo.get_attribute("value") == "Contenido original"


def test_editar_cancela_sin_cambios(driver, base_url):
    """Camino negativo: cancelar la edición conserva el texto original."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "No me toques")

    clic(driver, driver.find_element(By.CSS_SELECTOR, ".item .acciones a"))
    esperar(driver, EC.presence_of_element_located((By.CSS_SELECTOR, ".form-edicion")))
    clic(driver, driver.find_element(By.CSS_SELECTOR, ".form-edicion a"))
    esperar(driver, EC.presence_of_element_located((By.ID, "texto")))

    assert "No me toques" in textos_visibles(driver)


def test_editar_con_texto_vacio_no_guarda(driver, base_url):
    """Camino negativo: no se permite guardar una nota vacía.

    El campo tiene el atributo ``required``, así que el navegador bloquea
    el envío y la página permanece en modo edición sin modificar el dato.
    """
    abrir_index(driver, base_url)
    escribir_nota(driver, "Sobreviviente")

    clic(driver, driver.find_element(By.CSS_SELECTOR, ".item .acciones a"))
    esperar(driver, EC.presence_of_element_located((By.CSS_SELECTOR, ".form-edicion")))
    campo = driver.find_element(By.CSS_SELECTOR, ".form-edicion input")
    campo.clear()
    driver.find_element(By.CSS_SELECTOR, ".form-edicion button").click()

    # Sigue en modo edición: el envío fue rechazado antes de llegar al servidor.
    assert driver.find_elements(By.CSS_SELECTOR, ".form-edicion")

    # Al cancelar, la nota original sigue intacta.
    clic(driver, driver.find_element(By.CSS_SELECTOR, ".form-edicion a"))
    esperar(driver, EC.presence_of_element_located((By.ID, "texto")))
    assert "Sobreviviente" in textos_visibles(driver)
