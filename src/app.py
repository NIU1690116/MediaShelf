import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

from src.db import (
    actualitzar_element,
    actualitzar_estat_element,
    eliminar_element,
    inicialitzar_bd,
    inserir_element,
    llistar_elements,
    llistar_etiquetes,
    obtenir_element,
    obtenir_estadistiques,
    obtenir_ruta_bd,
)
from src.models import (
    ErrorValidacio,
    preparar_canvi_estat,
    preparar_element_per_actualitzacio,
    preparar_element_per_creacio,
)

BASE_DIR = Path(__file__).resolve().parent.parent


def crear_app(ruta_bd=None, testing=False):
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
    )
    app.config["SECRET_KEY"] = "mediashelf-dev"
    app.config["TESTING"] = testing
    app.config["RUTA_BD"] = str(obtenir_ruta_bd(ruta_bd))

    inicialitzar_bd(app.config["RUTA_BD"])

    @app.get("/")
    def index():
        filtres = {
            "cerca": request.args.get("cerca", "").strip(),
            "tipus": request.args.get("tipus", "").strip(),
            "estat": request.args.get("estat", "").strip(),
            "etiqueta": request.args.get("etiqueta", "").strip(),
            "ordre": request.args.get("ordre", "").strip(),
        }
        elements = llistar_elements(
            app.config["RUTA_BD"],
            cerca=filtres["cerca"] or None,
            tipus=filtres["tipus"] or None,
            estat=filtres["estat"] or None,
            etiqueta=filtres["etiqueta"] or None,
            ordre=filtres["ordre"] or None,
        )
        etiquetes = llistar_etiquetes(app.config["RUTA_BD"])
        return render_template(
            "index.html", elements=elements, etiquetes=etiquetes, filtres=filtres
        )

    @app.get("/estadistiques")
    def estadistiques():
        dades = obtenir_estadistiques(app.config["RUTA_BD"])
        return render_template("estadistiques.html", estadistiques=dades)

    @app.post("/elements")
    def crear_element():
        try:
            dades = preparar_element_per_creacio(
                titol=request.form.get("titol"),
                autor_creador=request.form.get("autor_creador"),
                tipus=request.form.get("tipus"),
                estat=request.form.get("estat"),
                nota=request.form.get("nota"),
                comentari=request.form.get("comentari"),
                etiquetes=request.form.get("etiquetes"),
            )
            inserir_element(dades, app.config["RUTA_BD"])
            flash("Element creat correctament.", "ok")
        except ErrorValidacio as exc:
            flash(str(exc), "error")
        return redirect(url_for("index"))

    @app.post("/elements/<int:element_id>/estat")
    def canviar_estat(element_id):
        element = obtenir_element(element_id, app.config["RUTA_BD"])
        if element is None:
            flash("L'element no existeix.", "error")
            return redirect(url_for("index"))

        try:
            dades = preparar_canvi_estat(
                estat_nou=request.form.get("estat"),
                nota=request.form.get("nota"),
                estat_anterior=element["estat"],
                data_finalitzacio_actual=element["data_finalitzacio"],
            )
            actualitzat = actualitzar_estat_element(element_id, dades, app.config["RUTA_BD"])
            if actualitzat == 0:
                flash("No s'ha pogut actualitzar l'element.", "error")
            else:
                flash("Estat actualitzat.", "ok")
        except ErrorValidacio as exc:
            flash(str(exc), "error")
        return redirect(url_for("index"))

    @app.get("/elements/<int:element_id>/editar")
    def editar_element_form(element_id):
        element = obtenir_element(element_id, app.config["RUTA_BD"])
        if element is None:
            flash("L'element no existeix.", "error")
            return redirect(url_for("index"))
        etiquetes_text = ", ".join(et.get("nom", "") for et in element["etiquetes"])
        return render_template("edit.html", element=element, etiquetes_text=etiquetes_text)

    @app.post("/elements/<int:element_id>/editar")
    def editar_element(element_id):
        element = obtenir_element(element_id, app.config["RUTA_BD"])
        if element is None:
            flash("L'element no existeix.", "error")
            return redirect(url_for("index"))

        try:
            dades = preparar_element_per_actualitzacio(
                titol=request.form.get("titol"),
                autor_creador=request.form.get("autor_creador"),
                tipus=request.form.get("tipus"),
                estat=request.form.get("estat"),
                nota=request.form.get("nota"),
                comentari=request.form.get("comentari"),
                estat_anterior=element["estat"],
                data_finalitzacio_actual=element["data_finalitzacio"],
                etiquetes=request.form.get("etiquetes"),
            )
            actualitzat = actualitzar_element(element_id, dades, app.config["RUTA_BD"])
            if actualitzat == 0:
                flash("No s'ha pogut actualitzar l'element.", "error")
            else:
                flash("Element actualitzat correctament.", "ok")
            return redirect(url_for("index"))
        except ErrorValidacio as exc:
            flash(str(exc), "error")
            element_form = dict(element)
            element_form.update(
                {
                    "titol": request.form.get("titol", ""),
                    "autor_creador": request.form.get("autor_creador", ""),
                    "tipus": request.form.get("tipus", ""),
                    "estat": request.form.get("estat", ""),
                    "nota": request.form.get("nota", ""),
                    "comentari": request.form.get("comentari", ""),
                }
            )
            return (
                render_template(
                    "edit.html",
                    element=element_form,
                    etiquetes_text=request.form.get("etiquetes", ""),
                ),
                400,
            )

    @app.post("/elements/<int:element_id>/eliminar")
    def eliminar_element_ruta(element_id):
        element = obtenir_element(element_id, app.config["RUTA_BD"])
        if element is None:
            flash("L'element no existeix.", "error")
            return redirect(url_for("index"))

        eliminats = eliminar_element(element_id, app.config["RUTA_BD"])
        if eliminats == 0:
            flash("No s'ha pogut eliminar l'element.", "error")
        else:
            flash("Element eliminat correctament.", "ok")
        return redirect(url_for("index"))

    return app


app = crear_app(os.environ.get("MEDIASHELF_DB"))


if __name__ == "__main__":
    app.run(debug=True)
