"""HU-03 · Eliminar una nota existente."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from utilidades import abrir_index, clic, esperar, escribir_nota, textos_visibles


def _eliminar_primera_nota(driver, aceptar: bool = True) -> None:
    """Elimina la nota más reciente manejando el diálogo de confirmación."""
    boton = driver.find_element(By.CSS_SELECTOR, ".item .acciones button.peligro")
    boton.click()

    dialogo = esperar(driver, EC.alert_is_present())
    if aceptar:
        dialogo.accept()
    else:
        dialogo.dismiss()

    esperar(driver, EC.presence_of_element_located((By.ID, "texto")))


def test_eliminar_nota_la_quita_del_listado(driver, base_url):
    """Camino feliz: la nota eliminada desaparece del listado."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Nota descartable")

    _eliminar_primera_nota(driver)

    assert textos_visibles(driver) == []
    assert "Todavía no hay notas" in driver.find_element(
        By.CSS_SELECTOR, ".lista"
    ).text


def test_eliminar_conserva_las_demas_notas(driver, base_url):
    """Solo se elimina la nota elegida, no el resto."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Sobreviviente")
    escribir_nota(driver, "Eliminable")

    _eliminar_primera_nota(driver)  # elimina "Eliminable" (la más reciente)

    textos = textos_visibles(driver)
    assert "Sobreviviente" in textos
    assert "Eliminable" not in textos


def test_el_botón_eliminar_pide_confirmacion(driver, base_url):
    """Camino negativo: aparece un diálogo de confirmación antes de borrar."""
    abrir_index(driver, base_url)
    escribir_nota(driver, "Protegida")

    _eliminar_primera_nota(driver, aceptar=False)  # el usuario cancela

    assert "Protegida" in textos_visibles(driver)
