import sqlite3
from pathlib import Path

RUTA_PROJECTE = Path(__file__).resolve().parent.parent
RUTA_BD_PER_DEFECTE = RUTA_PROJECTE / "data" / "mediashelf.db"


def obtenir_ruta_bd(ruta_bd=None):
    if ruta_bd is None:
        return RUTA_BD_PER_DEFECTE
    return Path(ruta_bd)


def obtenir_connexio(ruta_bd=None):
    ruta = obtenir_ruta_bd(ruta_bd)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(ruta)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def inicialitzar_bd(ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS elements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titol TEXT NOT NULL,
                autor_creador TEXT NOT NULL,
                tipus TEXT NOT NULL,
                estat TEXT NOT NULL DEFAULT 'pendent',
                nota INTEGER,
                comentari TEXT,
                data_finalitzacio TEXT,
                creat_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                CHECK (tipus IN ('llibre', 'comic', 'pellicula', 'joc')),
                CHECK (estat IN ('pendent', 'en_curs', 'acabat')),
                CHECK (nota IS NULL OR (nota >= 1 AND nota <= 10)),
                CHECK ((estat = 'acabat' AND data_finalitzacio IS NOT NULL) OR (estat != 'acabat' AND data_finalitzacio IS NULL)),
                CHECK ((estat = 'acabat') OR (estat != 'acabat' AND nota IS NULL))
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def llistar_elements(ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        files = conn.execute(
            """
            SELECT id, titol, autor_creador, tipus, estat, nota, comentari, data_finalitzacio, creat_en
            FROM elements
            ORDER BY id DESC
            """
        ).fetchall()
        return [dict(fila) for fila in files]
    finally:
        conn.close()


def obtenir_element(element_id, ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        fila = conn.execute(
            """
            SELECT id, titol, autor_creador, tipus, estat, nota, comentari, data_finalitzacio, creat_en
            FROM elements
            WHERE id = ?
            """,
            (element_id,),
        ).fetchone()
        return dict(fila) if fila else None
    finally:
        conn.close()


def inserir_element(dades, ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        cur = conn.execute(
            """
            INSERT INTO elements (titol, autor_creador, tipus, estat, nota, comentari, data_finalitzacio)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                dades["titol"],
                dades["autor_creador"],
                dades["tipus"],
                dades["estat"],
                dades["nota"],
                dades["comentari"],
                dades["data_finalitzacio"],
            ),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def actualitzar_estat_element(element_id, dades, ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        cur = conn.execute(
            """
            UPDATE elements
            SET estat = ?, nota = ?, data_finalitzacio = ?
            WHERE id = ?
            """,
            (dades["estat"], dades["nota"], dades["data_finalitzacio"], element_id),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def actualitzar_element(element_id, dades, ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        cur = conn.execute(
            """
            UPDATE elements
            SET titol = ?, autor_creador = ?, tipus = ?, estat = ?, nota = ?, comentari = ?, data_finalitzacio = ?
            WHERE id = ?
            """,
            (
                dades["titol"],
                dades["autor_creador"],
                dades["tipus"],
                dades["estat"],
                dades["nota"],
                dades["comentari"],
                dades["data_finalitzacio"],
                element_id,
            ),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def eliminar_element(element_id, ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        cur = conn.execute("DELETE FROM elements WHERE id = ?", (element_id,))
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
