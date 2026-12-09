"""HU-01 · Crear una nota desde el formulario (camino feliz y negativo)."""

from selenium.webdriver.common.by import By

from utilidades import (
    abrir_index,
    contador_notas,
    esperar,
    escribir_nota,
    textos_visibles,
)


def test_crear_nota_la_muestra_en_el_listado(driver, base_url):
    """Camino feliz: el usuario escribe una nota y aparece en la lista."""
    abrir_index(driver, base_url)

    escribir_nota(driver, "Comprar café para el sprint")

    assert "Comprar café para el sprint" in textos_visibles(driver)
    assert contador_notas(driver) == "notas guardadas (1)"


def test_crear_multiples_notas_mantiene_el_contador(driver, base_url):
    """El contador del listado refleja la cantidad de notas creadas."""
    abrir_index(driver, base_url)

    escribir_nota(driver, "Primera nota")
    escribir_nota(driver, "Segunda nota")

    assert contador_notas(driver) == "notas guardadas (2)"
    assert len(textos_visibles(driver)) == 2


def test_crear_nota_vacia_es_rechazada(driver, base_url):
    """Camino negativo: el navegador impide enviar un texto vacío."""
    abrir_index(driver, base_url)

    boton = driver.find_element(By.CSS_SELECTOR, ".formulario button")
    es_valido = driver.execute_script(
        "return document.getElementById('texto').checkValidity();"
    )

    assert es_valido is False  # el campo es requerido
    assert boton.is_displayed()


def test_crear_nota_con_espacios_no_envia_el_formulario(driver, base_url):
    """Camino negativo: solo espacios no producen una nota nueva."""
    abrir_index(driver, base_url)

    campo = driver.find_element(By.ID, "texto")
    campo.send_keys("   ")
    driver.find_element(By.CSS_SELECTOR, ".formulario button").click()

    assert len(textos_visibles(driver)) == 0


def test_el_campo_de_texto_limita_los_caracteres(driver, base_url):
    """Prueba de límites: el formulario no admite más de 280 caracteres."""
    abrir_index(driver, base_url)

    campo = driver.find_element(By.ID, "texto")
    longitud_maxima = campo.get_attribute("maxlength")

    assert longitud_maxima == "280"
