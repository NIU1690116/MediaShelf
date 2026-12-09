import os
import sys
import tempfile
from datetime import date
from pathlib import Path

import pytest

ARREL = Path(__file__).resolve().parents[1]
if str(ARREL) not in sys.path:
    sys.path.insert(0, str(ARREL))

from src.app import crear_app
from src.db import inicialitzar_bd, inserir_element, llistar_elements, obtenir_connexio, obtenir_element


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


def inserir_base(ruta_bd, **override):
    dades = {
        "titol": "Dune",
        "autor_creador": "Frank Herbert",
        "tipus": "llibre",
        "estat": "pendent",
        "nota": None,
        "comentari": "Comentari inicial",
        "data_finalitzacio": None,
    }
    dades.update(override)
    inicialitzar_bd(ruta_bd)
    return inserir_element(dades, ruta_bd)


def test_gs06_edicio_element_existent(client, ruta_bd_temporal):
    element_id = inserir_base(ruta_bd_temporal)

    resposta = client.post(
        f"/elements/{element_id}/editar",
        data={
            "titol": "Dune (edició revisada)",
            "autor_creador": "F. Herbert",
            "tipus": "llibre",
            "estat": "pendent",
            "nota": "",
            "comentari": "Comentari actualitzat",
        },
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    element = obtenir_element(element_id, ruta_bd_temporal)
    assert element["titol"] == "Dune (edició revisada)"
    assert element["autor_creador"] == "F. Herbert"
    assert element["comentari"] == "Comentari actualitzat"
    cos = resposta.data.decode("utf-8")
    assert "Dune (edició revisada)" in cos
    assert "Comentari actualitzat" in cos


def test_gs07_esborrat_element_amb_confirmacio(client, ruta_bd_temporal):
    element_id = inserir_base(ruta_bd_temporal)

    pagina = client.get("/")
    assert b"formulari-eliminar" in pagina.data
    assert b"confirm(" in client.get("/static/app.js").data

    resposta = client.post(f"/elements/{element_id}/eliminar", follow_redirects=True)

    assert resposta.status_code == 200
    assert obtenir_element(element_id, ruta_bd_temporal) is None
    assert llistar_elements(ruta_bd_temporal) == []
    assert b"Dune" not in resposta.data


def test_edicio_no_permet_nota_si_no_acabat(client, ruta_bd_temporal):
    element_id = inserir_base(ruta_bd_temporal, estat="en_curs")

    resposta = client.post(
        f"/elements/{element_id}/editar",
        data={
            "titol": "Dune",
            "autor_creador": "Frank Herbert",
            "tipus": "llibre",
            "estat": "en_curs",
            "nota": "8",
            "comentari": "x",
        },
    )

    assert resposta.status_code == 400
    element = obtenir_element(element_id, ruta_bd_temporal)
    assert element["estat"] == "en_curs"
    assert element["nota"] is None
    cos = resposta.data.decode("utf-8").lower()
    assert "acabat" in cos or "nota" in cos


def test_edicio_a_acabat_assigna_data_i_retorn_a_pendent_neteja(client, ruta_bd_temporal):
    element_id = inserir_base(ruta_bd_temporal, estat="en_curs")

    resposta = client.post(
        f"/elements/{element_id}/editar",
        data={
            "titol": "Dune",
            "autor_creador": "Frank Herbert",
            "tipus": "llibre",
            "estat": "acabat",
            "nota": "9",
            "comentari": "acabada",
        },
        follow_redirects=True,
    )
    assert resposta.status_code == 200
    element = obtenir_element(element_id, ruta_bd_temporal)
    assert element["estat"] == "acabat"
    assert element["nota"] == 9
    assert element["data_finalitzacio"] == date.today().isoformat()

    resposta = client.post(
        f"/elements/{element_id}/editar",
        data={
            "titol": "Dune",
            "autor_creador": "Frank Herbert",
            "tipus": "llibre",
            "estat": "pendent",
            "nota": "",
            "comentari": "tornada",
        },
        follow_redirects=True,
    )
    assert resposta.status_code == 200
    element = obtenir_element(element_id, ruta_bd_temporal)
    assert element["estat"] == "pendent"
    assert element["nota"] is None
    assert element["data_finalitzacio"] is None


def test_esborrat_element_inexistent_mostra_error(client, ruta_bd_temporal):
    inicialitzar_bd(ruta_bd_temporal)
    resposta = client.post("/elements/999/eliminar", follow_redirects=True)
    assert resposta.status_code == 200
    cos = resposta.data.decode("utf-8").lower()
    assert "no existeix" in cos
