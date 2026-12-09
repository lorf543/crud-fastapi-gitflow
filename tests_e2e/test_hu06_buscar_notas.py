"""HU-06 · Buscar notas por texto (incremento del Release 1)."""

from selenium.webdriver.common.by import By

from utilidades import (
    abrir_index,
    buscar,
    contador_notas,
    escribir_nota,
    textos_visibles,
)


def test_la_pagina_ofrece_el_campo_de_busqueda(driver, base_url):
    """El listado incluye un campo de búsqueda accesible."""
    abrir_index(driver, base_url)

    campo = driver.find_element(By.ID, "buscar")

    assert campo.is_displayed()
    assert campo.get_attribute("name") == "buscar"


def test_buscar_filtra_el_listado(driver, base_url):
    """Camino feliz: solo aparecen las notas que contienen el término."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Comprar café por la mañana")
    escribir_nota(driver, "Llamar al dentista")

    buscar(driver, "café")

    textos = textos_visibles(driver)
    assert textos == ["Comprar café por la mañana"]
    assert contador_notas(driver) == "notas guardadas (1)"


def test_buscar_ignora_mayusculas_y_tildes(driver, base_url):
    """La búsqueda no distingue mayúsculas ni tildes."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Reunión con el equipo")

    buscar(driver, "REUNION")

    assert textos_visibles(driver) == ["Reunión con el equipo"]


def test_buscar_sin_coincidencias_muestra_mensaje(driver, base_url):
    """Camino negativo: sin resultados aparece un aviso claro."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Nota existente")

    buscar(driver, "inexistente")

    mensaje = driver.find_element(By.CSS_SELECTOR, ".lista .vacio").text
    assert "No se encontraron notas" in mensaje
    assert "inexistente" in mensaje


def test_limpiar_la_busqueda_restaura_el_listado(driver, base_url):
    """El enlace Limpiar vuelve a mostrar todas las notas."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Comprar café")
    escribir_nota(driver, "Llamar al dentista")

    buscar(driver, "café")
    driver.find_element(By.CSS_SELECTOR, ".form-busqueda a").click()

    assert len(textos_visibles(driver)) == 2
    assert driver.find_element(By.ID, "buscar").get_attribute("value") == ""


def test_buscar_sin_termino_muestra_todo(driver, base_url):
    """Prueba de límites: enviar la búsqueda vacía no oculta nada."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Única nota")

    buscar(driver, "")

    assert textos_visibles(driver) == ["Única nota"]
