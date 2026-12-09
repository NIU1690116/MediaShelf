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
from src.db import inicialitzar_bd, inserir_element, llistar_elements, obtenir_connexio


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
def app(ruta_bd_temporal):
    aplicacio = crear_app(ruta_bd=ruta_bd_temporal, testing=True)
    return aplicacio


@pytest.fixture()
def client(app):
    return app.test_client()


def comptar_elements(ruta_bd):
    conn = obtenir_connexio(ruta_bd)
    try:
        return conn.execute("SELECT COUNT(*) AS total FROM elements").fetchone()["total"]
    finally:
        conn.close()


def test_gs01_alta_valida_element_pendent(client, ruta_bd_temporal):
    resposta = client.post(
        "/elements",
        data={
            "titol": "Dune",
            "autor_creador": "Frank Herbert",
            "tipus": "llibre",
            "estat": "pendent",
            "comentari": "Edició rústica",
        },
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    elements = llistar_elements(ruta_bd_temporal)
    assert len(elements) == 1
    element = elements[0]
    assert element["titol"] == "Dune"
    assert element["autor_creador"] == "Frank Herbert"
    assert element["tipus"] == "llibre"
    assert element["estat"] == "pendent"
    assert element["nota"] is None
    assert element["data_finalitzacio"] is None
    assert element["comentari"] == "Edició rústica"
    assert b"Dune" in resposta.data


def test_gs02_rebuig_alta_camps_obligatoris_buits(client, ruta_bd_temporal):
    resposta = client.post(
        "/elements",
        data={
            "titol": "",
            "autor_creador": "Frank Herbert",
            "tipus": "llibre",
            "estat": "pendent",
        },
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    assert comptar_elements(ruta_bd_temporal) == 0
    cos = resposta.data.decode("utf-8").lower()
    assert "obligatori" in cos or "error" in cos


def test_gs03_no_es_pot_puntuar_si_no_esta_acabat(client, ruta_bd_temporal):
    inicialitzar_bd(ruta_bd_temporal)
    element_id = inserir_element(
        {
            "titol": "Hollow Knight",
            "autor_creador": "Team Cherry",
            "tipus": "joc",
            "estat": "en_curs",
            "nota": None,
            "comentari": None,
            "data_finalitzacio": None,
        },
        ruta_bd_temporal,
    )

    resposta = client.post(
        f"/elements/{element_id}/estat",
        data={"estat": "en_curs", "nota": "8"},
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    conn = obtenir_connexio(ruta_bd_temporal)
    try:
        fila = conn.execute("SELECT estat, nota, data_finalitzacio FROM elements WHERE id = ?", (element_id,)).fetchone()
    finally:
        conn.close()
    assert fila["estat"] == "en_curs"
    assert fila["nota"] is None
    assert fila["data_finalitzacio"] is None
    cos = resposta.data.decode("utf-8").lower()
    assert "acabat" in cos or "nota" in cos


def test_gs04_transicio_a_acabat_assigna_data_i_nota(client, ruta_bd_temporal):
    inicialitzar_bd(ruta_bd_temporal)
    element_id = inserir_element(
        {
            "titol": "Hollow Knight",
            "autor_creador": "Team Cherry",
            "tipus": "joc",
            "estat": "en_curs",
            "nota": None,
            "comentari": None,
            "data_finalitzacio": None,
        },
        ruta_bd_temporal,
    )

    resposta = client.post(
        f"/elements/{element_id}/estat",
        data={"estat": "acabat", "nota": "9"},
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    conn = obtenir_connexio(ruta_bd_temporal)
    try:
        fila = conn.execute("SELECT estat, nota, data_finalitzacio FROM elements WHERE id = ?", (element_id,)).fetchone()
    finally:
        conn.close()
    assert fila["estat"] == "acabat"
    assert fila["nota"] == 9
    assert fila["data_finalitzacio"] == date.today().isoformat()


def test_gs05_retorn_a_pendent_esborra_nota_i_data(client, ruta_bd_temporal):
    inicialitzar_bd(ruta_bd_temporal)
    element_id = inserir_element(
        {
            "titol": "The Wire",
            "autor_creador": "David Simon",
            "tipus": "pellicula",
            "estat": "acabat",
            "nota": 8,
            "comentari": "Sèrie recomanada",
            "data_finalitzacio": "2026-10-15",
        },
        ruta_bd_temporal,
    )

    resposta = client.post(
        f"/elements/{element_id}/estat",
        data={"estat": "pendent", "nota": ""},
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    conn = obtenir_connexio(ruta_bd_temporal)
    try:
        fila = conn.execute("SELECT estat, nota, data_finalitzacio FROM elements WHERE id = ?", (element_id,)).fetchone()
    finally:
        conn.close()
    assert fila["estat"] == "pendent"
    assert fila["nota"] is None
    assert fila["data_finalitzacio"] is None
