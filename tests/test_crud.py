"""Pruebas de la capa de persistencia y de las reglas de negocio."""

import pytest

from app import crud


def test_crear_nota_guarda_el_texto_normalizado() -> None:
    nota = crud.crear_nota("  Mi primera nota  ")

    assert nota["id"] > 0
    assert nota["texto"] == "Mi primera nota"
    assert nota["creado_en"] == nota["actualizado_en"]


def test_listar_notas_devuelve_las_mas_recientes_primero() -> None:
    crud.crear_nota("primera")
    crud.crear_nota("segunda")

    textos = [nota["texto"] for nota in crud.listar_notas()]

    assert textos == ["segunda", "primera"]


def test_obtener_nota_inexistente_devuelve_none() -> None:
    assert crud.obtener_nota(999) is None


def test_actualizar_nota_cambia_el_texto() -> None:
    nota = crud.crear_nota("texto original")

    actualizada = crud.actualizar_nota(nota["id"], "texto corregido")

    assert actualizada is not None
    assert actualizada["texto"] == "texto corregido"
    assert actualizada["creado_en"] == nota["creado_en"]


def test_actualizar_nota_inexistente_devuelve_none() -> None:
    assert crud.actualizar_nota(999, "cualquier cosa") is None


def test_eliminar_nota_la_quita_del_listado() -> None:
    nota = crud.crear_nota("efímera")

    assert crud.eliminar_nota(nota["id"]) is True
    assert crud.listar_notas() == []


def test_eliminar_nota_inexistente_devuelve_false() -> None:
    assert crud.eliminar_nota(999) is False


def test_contar_notas_refleja_los_registros() -> None:
    assert crud.contar_notas() == 0

    crud.crear_nota("una")
    crud.crear_nota("dos")

    assert crud.contar_notas() == 2


@pytest.mark.parametrize("texto", ["", "   ", None])
def test_texto_vacio_es_rechazado(texto) -> None:
    with pytest.raises(crud.TextoInvalidoError):
        crud.crear_nota(texto)


def test_texto_demasiado_largo_es_rechazado() -> None:
    with pytest.raises(crud.TextoInvalidoError):
        crud.crear_nota("a" * (crud.LONGITUD_MAXIMA + 1))


# ---------------------------------------------------------------------------
# Búsqueda de notas
# ---------------------------------------------------------------------------
def test_buscar_notas_encuentra_coincidencias_parciales() -> None:
    crud.crear_nota("Comprar café por la mañana")
    crud.crear_nota("Llamar al dentista")

    resultados = crud.buscar_notas("café")

    assert [nota["texto"] for nota in resultados] == ["Comprar café por la mañana"]


def test_buscar_notas_ignora_mayusculas_y_minusculas() -> None:
    crud.crear_nota("Reunión con el equipo")

    assert crud.buscar_notas("REUNIÓN") != []
    assert crud.buscar_notas("reunión") != []


def test_buscar_notas_con_termino_vacio_devuelve_todo() -> None:
    crud.crear_nota("primera")
    crud.crear_nota("segunda")

    assert len(crud.buscar_notas("")) == 2
    assert len(crud.buscar_notas(None)) == 2
    assert len(crud.buscar_notas("   ")) == 2


def test_buscar_notas_sin_coincidencias_devuelve_lista_vacia() -> None:
    crud.crear_nota("nota existente")

    assert crud.buscar_notas("inexistente") == []


def test_buscar_notas_es_insensible_a_caracteres_comodin() -> None:
    crud.crear_nota("tengo un 100% de energía")
    crud.crear_nota("nota sin porcentaje")

    resultados = crud.buscar_notas("%")

    assert [nota["texto"] for nota in resultados] == ["tengo un 100% de energía"]


def test_buscar_notas_respeta_el_orden_mas_reciente_primero() -> None:
    crud.crear_nota("comprar pan")
    crud.crear_nota("comprar leche")

    resultados = crud.buscar_notas("comprar")

    assert [nota["texto"] for nota in resultados] == [
        "comprar leche",
        "comprar pan",
    ]
