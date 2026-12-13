import os
import sys
from datetime import date
from pathlib import Path

ARREL = Path(__file__).resolve().parent.parent
if str(ARREL) not in sys.path:
    sys.path.insert(0, str(ARREL))

from src.db import inicialitzar_bd, inserir_element, obtenir_connexio, obtenir_ruta_bd
from src.models import (
    ESTATS_VALID,
    ErrorValidacio,
    normalitzar_estat_creacio,
    normalitzar_etiquetes,
    normalitzar_nota,
    validar_camps_obligatoris,
)

ELEMENTS_DEMO = [
    {
        "titol": "Dune",
        "autor_creador": "Frank Herbert",
        "tipus": "llibre",
        "estat": "acabat",
        "nota": 9,
        "comentari": "Un clàssic imprescindible de la ciència-ficció.",
        "data_finalitzacio": "2026-01-15",
        "etiquetes": ["ciència-ficció", "recomanat"],
    },
    {
        "titol": "El Senyor dels Anells",
        "autor_creador": "J. R. R. Tolkien",
        "tipus": "llibre",
        "estat": "acabat",
        "nota": 10,
        "comentari": "Fantasia èpica per rellegir.",
        "data_finalitzacio": "2026-02-20",
        "etiquetes": ["fantasia", "recomanat"],
    },
    {
        "titol": "Watchmen",
        "autor_creador": "Alan Moore i Dave Gibbons",
        "tipus": "comic",
        "estat": "acabat",
        "nota": 10,
        "comentari": "Una obra de referència del còmic.",
        "data_finalitzacio": "2026-03-10",
        "etiquetes": ["superherois", "recomanat"],
    },
    {
        "titol": "Persèpolis",
        "autor_creador": "Marjane Satrapi",
        "tipus": "comic",
        "estat": "en_curs",
        "nota": None,
        "comentari": "Lectura actual.",
        "data_finalitzacio": None,
        "etiquetes": ["memòria", "graphic-novel"],
    },
    {
        "titol": "Blade Runner",
        "autor_creador": "Ridley Scott",
        "tipus": "pellicula",
        "estat": "acabat",
        "nota": 8,
        "comentari": "Estètica inoblidable.",
        "data_finalitzacio": "2026-04-05",
        "etiquetes": ["ciència-ficció", "retro"],
    },
    {
        "titol": "Parasite",
        "autor_creador": "Bong Joon-ho",
        "tipus": "pellicula",
        "estat": "pendent",
        "nota": None,
        "comentari": "Pendent de veure.",
        "data_finalitzacio": None,
        "etiquetes": ["thriller"],
    },
    {
        "titol": "Hollow Knight",
        "autor_creador": "Team Cherry",
        "tipus": "joc",
        "estat": "acabat",
        "nota": 9,
        "comentari": "Metroidvania exigent i preciós.",
        "data_finalitzacio": "2026-05-12",
        "etiquetes": ["indie", "recomanat"],
    },
    {
        "titol": "The Legend of Zelda: Breath of the Wild",
        "autor_creador": "Nintendo",
        "tipus": "joc",
        "estat": "en_curs",
        "nota": None,
        "comentari": "Exploració sense presses.",
        "data_finalitzacio": None,
        "etiquetes": ["aventura"],
    },
    {
        "titol": "Neuromancer",
        "autor_creador": "William Gibson",
        "tipus": "llibre",
        "estat": "pendent",
        "nota": None,
        "comentari": "A la llista de properes lectures.",
        "data_finalitzacio": None,
        "etiquetes": ["ciència-ficció", "cyberpunk"],
    },
    {
        "titol": "Celeste",
        "autor_creador": "Maddy Makes Games",
        "tipus": "joc",
        "estat": "acabat",
        "nota": 8,
        "comentari": "Plataformes precises i emotives.",
        "data_finalitzacio": "2026-06-18",
        "etiquetes": ["indie", "retro"],
    },
]


def _netejar_text(valor):
    if valor is None:
        return ""
    return str(valor).strip()


def preparar_element_demo(dades):
    titol, autor_creador, tipus, estat = validar_camps_obligatoris(
        dades.get("titol"),
        dades.get("autor_creador"),
        dades.get("tipus"),
        dades.get("estat"),
    )
    estat_final = normalitzar_estat_creacio(estat)
    if estat_final not in ESTATS_VALID:
        raise ErrorValidacio("L'estat no és vàlid.")

    if estat_final == "acabat":
        nota = normalitzar_nota(dades.get("nota"), estat_final)
        data_finalitzacio = _netejar_text(dades.get("data_finalitzacio"))
        if not data_finalitzacio:
            data_finalitzacio = date.today().isoformat()
        try:
            date.fromisoformat(data_finalitzacio)
        except ValueError:
            raise ErrorValidacio("La data de finalització ha de tenir format YYYY-MM-DD.")
    else:
        # Regla de negoci: fora de l'estat 'acabat' no hi ha nota ni data de finalització.
        nota = None
        data_finalitzacio = None

    return {
        "titol": titol,
        "autor_creador": autor_creador,
        "tipus": tipus,
        "estat": estat_final,
        "nota": nota,
        "comentari": _netejar_text(dades.get("comentari")) or None,
        "data_finalitzacio": data_finalitzacio,
        "etiquetes": normalitzar_etiquetes(dades.get("etiquetes")),
    }


def poblar_bd_si_buida(ruta_bd=None):
    inicialitzar_bd(ruta_bd)

    conn = obtenir_connexio(ruta_bd)
    try:
        total = conn.execute("SELECT COUNT(*) AS total FROM elements").fetchone()["total"]
    finally:
        conn.close()

    if total:
        return 0

    insertats = 0
    for dades in ELEMENTS_DEMO:
        inserir_element(preparar_element_demo(dades), ruta_bd)
        insertats += 1
    return insertats


if __name__ == "__main__":
    ruta = obtenir_ruta_bd(os.environ.get("MEDIASHELF_DB"))
    insertats = poblar_bd_si_buida(ruta)
    if insertats:
        print(f"S'han inserit {insertats} elements de demostració a {ruta}.")
    else:
        print(f"La base de dades ja conté elements; no s'ha modificat: {ruta}.")
