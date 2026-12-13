import sqlite3
from pathlib import Path

from src.models import ESTATS_VALID, TIPUS_VALID

RUTA_PROJECTE = Path(__file__).resolve().parent.parent
RUTA_BD_PER_DEFECTE = RUTA_PROJECTE / "data" / "mediashelf.db"

ORDENACIONS_VALIDES = {
    "nota": "ORDER BY e.nota IS NULL, e.nota DESC, e.id DESC",
    "data_finalitzacio": "ORDER BY e.data_finalitzacio IS NULL, e.data_finalitzacio DESC, e.id DESC",
    "titol": "ORDER BY e.titol COLLATE NOCASE ASC, e.id ASC",
}
ORDENACIO_PER_DEFECTE = "ORDER BY e.id DESC"
ORDRE_TIPUS = ("llibre", "comic", "pellicula", "joc")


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
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS etiquetes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL COLLATE NOCASE UNIQUE
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS element_etiqueta (
                element_id INTEGER NOT NULL,
                etiqueta_id INTEGER NOT NULL,
                PRIMARY KEY (element_id, etiqueta_id),
                FOREIGN KEY (element_id) REFERENCES elements(id) ON DELETE CASCADE,
                FOREIGN KEY (etiqueta_id) REFERENCES etiquetes(id) ON DELETE CASCADE
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def llistar_etiquetes(ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        files = conn.execute(
            "SELECT id, nom FROM etiquetes ORDER BY nom COLLATE NOCASE"
        ).fetchall()
        return [dict(fila) for fila in files]
    finally:
        conn.close()


def obtenir_estadistiques(ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        acabats_per_mes = [
            dict(fila)
            for fila in conn.execute(
                """
                SELECT substr(data_finalitzacio, 1, 7) AS mes, COUNT(*) AS total
                FROM elements
                WHERE estat = 'acabat' AND data_finalitzacio IS NOT NULL
                GROUP BY mes
                ORDER BY mes ASC
                """
            ).fetchall()
        ]

        totals_per_tipus = {
            fila["tipus"]: {"total": fila["total"], "mitjana": fila["mitjana"]}
            for fila in conn.execute(
                """
                SELECT tipus, COUNT(*) AS total, AVG(nota) AS mitjana
                FROM elements
                WHERE estat = 'acabat' AND nota IS NOT NULL
                GROUP BY tipus
                """
            ).fetchall()
        }
        nota_mitjana_per_tipus = []
        for tipus in ORDRE_TIPUS:
            dades = totals_per_tipus.get(tipus, {"total": 0, "mitjana": None})
            mitjana = dades["mitjana"]
            nota_mitjana_per_tipus.append(
                {
                    "tipus": tipus,
                    "total": dades["total"],
                    "mitjana": round(mitjana, 2) if mitjana is not None else None,
                }
            )

        total_elements = conn.execute(
            "SELECT COUNT(*) AS total FROM elements"
        ).fetchone()["total"]
        total_acabats = conn.execute(
            "SELECT COUNT(*) AS total FROM elements WHERE estat = 'acabat'"
        ).fetchone()["total"]

        return {
            "acabats_per_mes": acabats_per_mes,
            "nota_mitjana_per_tipus": nota_mitjana_per_tipus,
            "total_elements": total_elements,
            "total_acabats": total_acabats,
        }
    finally:
        conn.close()


def obtenir_etiquetes_element(element_id, ruta_bd=None):
    conn = obtenir_connexio(ruta_bd)
    try:
        files = conn.execute(
            """
            SELECT e.id, e.nom
            FROM etiquetes e
            JOIN element_etiqueta ee ON ee.etiqueta_id = e.id
            WHERE ee.element_id = ?
            ORDER BY e.nom COLLATE NOCASE
            """,
            (element_id,),
        ).fetchall()
        return [dict(fila) for fila in files]
    finally:
        conn.close()


def _obtenir_o_crear_etiqueta(conn, nom):
    conn.execute("INSERT OR IGNORE INTO etiquetes (nom) VALUES (?)", (nom,))
    fila = conn.execute(
        "SELECT id FROM etiquetes WHERE nom = ?", (nom,)
    ).fetchone()
    return fila["id"]


def _sincronitzar_etiquetes(conn, element_id, noms_etiquetes):
    conn.execute("DELETE FROM element_etiqueta WHERE element_id = ?", (element_id,))
    for nom in noms_etiquetes:
        etiqueta_id = _obtenir_o_crear_etiqueta(conn, nom)
        conn.execute(
            "INSERT OR IGNORE INTO element_etiqueta (element_id, etiqueta_id) VALUES (?, ?)",
            (element_id, etiqueta_id),
        )


def _agrupar_etiquetes_per_element(conn):
    files = conn.execute(
        """
        SELECT ee.element_id, e.id, e.nom
        FROM element_etiqueta ee
        JOIN etiquetes e ON e.id = ee.etiqueta_id
        ORDER BY e.nom COLLATE NOCASE
        """
    ).fetchall()
    agrupades = {}
    for fila in files:
        agrupades.setdefault(fila["element_id"], []).append(
            {"id": fila["id"], "nom": fila["nom"]}
        )
    return agrupades


def _ordenacio_sql(ordre):
    return ORDENACIONS_VALIDES.get((ordre or "").strip(), ORDENACIO_PER_DEFECTE)


def llistar_elements(ruta_bd=None, cerca=None, tipus=None, estat=None, etiqueta=None, ordre=None):
    condicions = []
    parametres = []

    cerca = (cerca or "").strip()
    if cerca:
        condicions.append("(LOWER(e.titol) LIKE ? OR LOWER(e.autor_creador) LIKE ?)")
        patro = f"%{cerca.lower()}%"
        parametres.extend([patro, patro])

    tipus = (tipus or "").strip()
    if tipus in TIPUS_VALID:
        condicions.append("e.tipus = ?")
        parametres.append(tipus)

    estat = (estat or "").strip()
    if estat in ESTATS_VALID:
        condicions.append("e.estat = ?")
        parametres.append(estat)

    etiqueta = (etiqueta or "").strip()
    if etiqueta:
        condicions.append(
            """
            EXISTS (
                SELECT 1 FROM element_etiqueta ee
                JOIN etiquetes et ON et.id = ee.etiqueta_id
                WHERE ee.element_id = e.id AND et.nom = ?
            )
            """
        )
        parametres.append(etiqueta)

    consulta = """
        SELECT e.id, e.titol, e.autor_creador, e.tipus, e.estat, e.nota,
               e.comentari, e.data_finalitzacio, e.creat_en
        FROM elements e
    """
    if condicions:
        consulta += " WHERE " + " AND ".join(condicions)
    consulta += " " + _ordenacio_sql(ordre)

    conn = obtenir_connexio(ruta_bd)
    try:
        files = conn.execute(consulta, parametres).fetchall()
        etiquetes_per_element = _agrupar_etiquetes_per_element(conn)
        resultat = []
        for fila in files:
            element = dict(fila)
            element["etiquetes"] = etiquetes_per_element.get(element["id"], [])
            resultat.append(element)
        return resultat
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
        if not fila:
            return None
        element = dict(fila)
        element["etiquetes"] = _agrupar_etiquetes_per_element(conn).get(element_id, [])
        return element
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
        element_id = cur.lastrowid
        if dades.get("etiquetes") is not None:
            _sincronitzar_etiquetes(conn, element_id, dades["etiquetes"])
        conn.commit()
        return element_id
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
        if dades.get("etiquetes") is not None:
            _sincronitzar_etiquetes(conn, element_id, dades["etiquetes"])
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
