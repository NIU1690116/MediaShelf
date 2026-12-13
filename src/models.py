from dataclasses import dataclass
from datetime import date

TIPUS_VALID = {"llibre", "comic", "pellicula", "joc"}
ESTATS_VALID = {"pendent", "en_curs", "acabat"}


class ErrorValidacio(ValueError):
    pass


def _netejar_text(valor):
    if valor is None:
        return ""
    return str(valor).strip()


def normalitzar_etiquetes(etiquetes):
    if etiquetes is None:
        return []
    if isinstance(etiquetes, str):
        valors = etiquetes.split(",")
    else:
        valors = list(etiquetes)

    vistes = set()
    resultat = []
    for valor in valors:
        nom = _netejar_text(valor)
        if not nom:
            continue
        clau = nom.casefold()
        if clau in vistes:
            continue
        vistes.add(clau)
        resultat.append(nom)
    return resultat


def validar_camps_obligatoris(titol, autor_creador, tipus, estat=None):
    titol_net = _netejar_text(titol)
    autor_net = _netejar_text(autor_creador)
    tipus_net = _netejar_text(tipus).lower()
    estat_net = _netejar_text(estat).lower() if estat is not None and _netejar_text(estat) else ""

    if not titol_net:
        raise ErrorValidacio("El títol és obligatori.")
    if not autor_net:
        raise ErrorValidacio("L'autor/creador és obligatori.")
    if tipus_net not in TIPUS_VALID:
        raise ErrorValidacio("El tipus no és vàlid.")
    if estat_net and estat_net not in ESTATS_VALID:
        # Per a creació/edició amb estat explícit invàlid, es rebutja.
        raise ErrorValidacio("L'estat no és vàlid.")

    return titol_net, autor_net, tipus_net, estat_net


def normalitzar_estat_creacio(estat):
    estat_net = _netejar_text(estat).lower()
    if estat_net in ESTATS_VALID:
        return estat_net
    return "pendent"


def normalitzar_nota(nota, estat):
    if nota is None or (isinstance(nota, str) and nota.strip() == ""):
        return None

    if estat != "acabat":
        # Regla de negoci: només es pot puntuar un element acabat.
        raise ErrorValidacio("Només es pot assignar nota quan l'estat és 'acabat'.")

    try:
        nota_enter = int(nota)
    except (TypeError, ValueError):
        raise ErrorValidacio("La nota ha de ser un enter entre 1 i 10.")

    if nota_enter < 1 or nota_enter > 10:
        raise ErrorValidacio("La nota ha de ser un enter entre 1 i 10.")
    return nota_enter


def calcular_data_finalitzacio(estat_nou, estat_anterior=None, data_finalitzacio_actual=None):
    if estat_nou == "acabat":
        if estat_anterior == "acabat" and data_finalitzacio_actual:
            return data_finalitzacio_actual
        return date.today().isoformat()
    return None


def preparar_element_per_creacio(titol, autor_creador, tipus, estat=None, nota=None, comentari=None, etiquetes=None):
    titol_net, autor_net, tipus_net, estat_net = validar_camps_obligatoris(
        titol, autor_creador, tipus, estat
    )
    estat_final = normalitzar_estat_creacio(estat_net)
    nota_final = normalitzar_nota(nota, estat_final)
    data_finalitzacio = calcular_data_finalitzacio(estat_final)
    comentari_net = _netejar_text(comentari) or None
    return {
        "titol": titol_net,
        "autor_creador": autor_net,
        "tipus": tipus_net,
        "estat": estat_final,
        "nota": nota_final,
        "comentari": comentari_net,
        "data_finalitzacio": data_finalitzacio,
        "etiquetes": normalitzar_etiquetes(etiquetes),
    }


def preparar_canvi_estat(estat_nou, nota=None, estat_anterior=None, data_finalitzacio_actual=None):
    estat_net = _netejar_text(estat_nou).lower()
    if estat_net not in ESTATS_VALID:
        raise ErrorValidacio("L'estat no és vàlid.")

    if estat_net == "pendent":
        # En tornar a pendent, s'esborra nota i data de finalització.
        return {
            "estat": "pendent",
            "nota": None,
            "data_finalitzacio": None,
        }

    nota_final = normalitzar_nota(nota, estat_net)
    data_finalitzacio = calcular_data_finalitzacio(
        estat_net,
        estat_anterior=estat_anterior,
        data_finalitzacio_actual=data_finalitzacio_actual,
    )
    return {
        "estat": estat_net,
        "nota": nota_final,
        "data_finalitzacio": data_finalitzacio,
    }


@dataclass
class Element:
    id: int | None
    titol: str
    autor_creador: str
    tipus: str
    estat: str = "pendent"
    nota: int | None = None
    comentari: str | None = None
    data_finalitzacio: str | None = None
    creat_en: str | None = None

    def validar(self):
        preparar_element_per_creacio(
            self.titol,
            self.autor_creador,
            self.tipus,
            self.estat,
            self.nota,
            self.comentari,
        )

    def canviar_estat(self, nou_estat, nota=None):
        dades = preparar_canvi_estat(
            nou_estat,
            nota=nota,
            estat_anterior=self.estat,
            data_finalitzacio_actual=self.data_finalitzacio,
        )
        self.estat = dades["estat"]
        self.nota = dades["nota"]
        self.data_finalitzacio = dades["data_finalitzacio"]
        return self


def preparar_element_per_actualitzacio(
    titol,
    autor_creador,
    tipus,
    estat,
    nota=None,
    comentari=None,
    estat_anterior=None,
    data_finalitzacio_actual=None,
    etiquetes=None,
):
    titol_net, autor_net, tipus_net, estat_net = validar_camps_obligatoris(
        titol, autor_creador, tipus, estat
    )
    if not estat_net:
        raise ErrorValidacio("L'estat és obligatori.")

    nota_final = normalitzar_nota(nota, estat_net)
    data_finalitzacio = calcular_data_finalitzacio(
        estat_net,
        estat_anterior=estat_anterior,
        data_finalitzacio_actual=data_finalitzacio_actual,
    )
    if estat_net == "pendent":
        nota_final = None
        data_finalitzacio = None

    comentari_net = _netejar_text(comentari) or None
    return {
        "titol": titol_net,
        "autor_creador": autor_net,
        "tipus": tipus_net,
        "estat": estat_net,
        "nota": nota_final,
        "comentari": comentari_net,
        "data_finalitzacio": data_finalitzacio,
        "etiquetes": normalitzar_etiquetes(etiquetes),
    }
