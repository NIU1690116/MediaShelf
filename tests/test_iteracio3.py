import os
import sys
import tempfile
from pathlib import Path

import pytest

ARREL = Path(__file__).resolve().parents[1]
if str(ARREL) not in sys.path:
    sys.path.insert(0, str(ARREL))

from src.app import crear_app
from src.db import (
    inicialitzar_bd,
    inserir_element,
    llistar_elements,
    obtenir_element,
    obtenir_estadistiques,
)
from src.seed import poblar_bd_si_buida, preparar_element_demo


@pytest.fixture()
def ruta_bd_temporal():
    fd, ruta = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.unlink(ruta)
    try:
        yield ruta
    finally:
        if os.path.exists(ruta):
            os.unlink(ruta)


@pytest.fixture()
def client(ruta_bd_temporal):
    app = crear_app(ruta_bd=ruta_bd_temporal, testing=True)
    return app.test_client()


def crear_element(client, **override):
    dades = {
        "titol": "Element",
        "autor_creador": "Autor",
        "tipus": "llibre",
        "estat": "pendent",
        "nota": "",
        "comentari": "",
        "etiquetes": "",
    }
    dades.update(override)
    resposta = client.post("/elements", data=dades, follow_redirects=True)
    assert resposta.status_code == 200
    return resposta


def test_gs08_cerca_i_filtres_combinables(client, ruta_bd_temporal):
    crear_element(
        client,
        titol="Dune",
        autor_creador="Frank Herbert",
        tipus="llibre",
        estat="acabat",
        nota="9",
        etiquetes="ciència-ficció, recomanat",
    )
    crear_element(
        client,
        titol="Dune Messiah",
        autor_creador="Frank Herbert",
        tipus="llibre",
        estat="en_curs",
        etiquetes="ciència-ficció",
    )
    crear_element(
        client,
        titol="El Senyor dels Anells",
        autor_creador="J. R. R. Tolkien",
        tipus="llibre",
        estat="acabat",
        nota="10",
        etiquetes="fantasia",
    )
    crear_element(
        client,
        titol="Dune (videojoc)",
        autor_creador="Cryo Interactive",
        tipus="joc",
        estat="acabat",
        nota="6",
        etiquetes="retro",
    )

    resposta = client.get(
        "/",
        query_string={
            "cerca": "dune",
            "estat": "acabat",
            "etiqueta": "ciència-ficció",
        },
    )

    assert resposta.status_code == 200
    cos = resposta.data.decode("utf-8")
    assert "Dune" in cos
    assert "Dune Messiah" not in cos
    assert "El Senyor dels Anells" not in cos
    assert "Dune (videojoc)" not in cos

    resposta_autor = client.get("/", query_string={"cerca": "FRANK"})
    cos_autor = resposta_autor.data.decode("utf-8")
    assert "Dune" in cos_autor
    assert "Dune Messiah" in cos_autor
    assert "El Senyor dels Anells" not in cos_autor


def test_gs09_ordenacio_per_nota_descendent(client, ruta_bd_temporal):
    crear_element(
        client,
        titol="Nota Set",
        autor_creador="Autor A",
        estat="acabat",
        nota="7",
    )
    crear_element(
        client,
        titol="Nota Deu",
        autor_creador="Autor B",
        estat="acabat",
        nota="10",
    )
    crear_element(
        client,
        titol="Nota Nou",
        autor_creador="Autor C",
        estat="acabat",
        nota="9",
    )

    resposta = client.get("/", query_string={"ordre": "nota"})

    assert resposta.status_code == 200
    cos = resposta.data.decode("utf-8")
    posicio_deu = cos.index("Nota Deu")
    posicio_nou = cos.index("Nota Nou")
    posicio_set = cos.index("Nota Set")
    assert posicio_deu < posicio_nou < posicio_set

    notes = [element["nota"] for element in llistar_elements(ruta_bd_temporal, ordre="nota")]
    assert notes == [10, 9, 7]


def test_gs10_etiquetes_i_panell_estadistiques(client, ruta_bd_temporal):
    inicialitzar_bd(ruta_bd_temporal)
    elements = [
        {
            "titol": "Dune",
            "autor_creador": "Frank Herbert",
            "tipus": "llibre",
            "estat": "acabat",
            "nota": 9,
            "comentari": None,
            "data_finalitzacio": "2026-01-15",
            "etiquetes": ["ciència-ficció", "recomanat"],
        },
        {
            "titol": "Watchmen",
            "autor_creador": "Alan Moore",
            "tipus": "comic",
            "estat": "acabat",
            "nota": 10,
            "comentari": None,
            "data_finalitzacio": "2026-01-20",
            "etiquetes": ["recomanat"],
        },
        {
            "titol": "Hollow Knight",
            "autor_creador": "Team Cherry",
            "tipus": "joc",
            "estat": "acabat",
            "nota": 8,
            "comentari": None,
            "data_finalitzacio": "2026-02-05",
            "etiquetes": ["retro"],
        },
        {
            "titol": "Pendent de veure",
            "autor_creador": "Algú",
            "tipus": "pellicula",
            "estat": "pendent",
            "nota": None,
            "comentari": None,
            "data_finalitzacio": None,
            "etiquetes": ["retro"],
        },
    ]
    ids = [inserir_element(dades, ruta_bd_temporal) for dades in elements]

    dune = obtenir_element(ids[0], ruta_bd_temporal)
    assert sorted(et["nom"] for et in dune["etiquetes"]) == ["ciència-ficció", "recomanat"]

    estadistiques = obtenir_estadistiques(ruta_bd_temporal)
    assert estadistiques["acabats_per_mes"] == [
        {"mes": "2026-01", "total": 2},
        {"mes": "2026-02", "total": 1},
    ]
    mitjanes = {
        fila["tipus"]: fila["mitjana"] for fila in estadistiques["nota_mitjana_per_tipus"]
    }
    assert mitjanes["llibre"] == 9.0
    assert mitjanes["comic"] == 10.0
    assert mitjanes["joc"] == 8.0
    assert mitjanes["pellicula"] is None

    resposta = client.get("/estadistiques")

    assert resposta.status_code == 200
    cos = resposta.data.decode("utf-8")
    assert "2026-01" in cos
    assert "2026-02" in cos
    assert "9.00" in cos
    assert "10.00" in cos


def test_gs11_seed_idempotent_i_regles_negoci(ruta_bd_temporal):
    insertats = poblar_bd_si_buida(ruta_bd_temporal)

    assert insertats == 10
    elements = llistar_elements(ruta_bd_temporal)
    assert len(elements) == 10
    assert {element["tipus"] for element in elements} == {
        "llibre",
        "comic",
        "pellicula",
        "joc",
    }
    assert all(element["etiquetes"] for element in elements)

    for element in elements:
        if element["estat"] == "acabat":
            assert element["nota"] is not None
            assert 1 <= element["nota"] <= 10
            assert element["data_finalitzacio"] is not None
        else:
            assert element["nota"] is None
            assert element["data_finalitzacio"] is None

    mesos = {
        element["data_finalitzacio"][:7]
        for element in elements
        if element["data_finalitzacio"]
    }
    assert len(mesos) == 6

    assert poblar_bd_si_buida(ruta_bd_temporal) == 0
    assert len(llistar_elements(ruta_bd_temporal)) == 10


def test_seed_no_duplica_si_ja_hi_ha_elements(ruta_bd_temporal):
    inicialitzar_bd(ruta_bd_temporal)
    inserir_element(
        {
            "titol": "Element propi",
            "autor_creador": "Autor",
            "tipus": "llibre",
            "estat": "pendent",
            "nota": None,
            "comentari": None,
            "data_finalitzacio": None,
        },
        ruta_bd_temporal,
    )

    assert poblar_bd_si_buida(ruta_bd_temporal) == 0
    elements = llistar_elements(ruta_bd_temporal)
    assert len(elements) == 1
    assert elements[0]["titol"] == "Element propi"


def test_seed_reseteja_nota_i_data_fora_d_estat_acabat():
    dades = preparar_element_demo(
        {
            "titol": "Torna a pendent",
            "autor_creador": "Autor",
            "tipus": "llibre",
            "estat": "pendent",
            "nota": 8,
            "data_finalitzacio": "2026-02-01",
            "etiquetes": ["prova"],
        }
    )

    assert dades["estat"] == "pendent"
    assert dades["nota"] is None
    assert dades["data_finalitzacio"] is None
