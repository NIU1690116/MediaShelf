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
    obtenir_element,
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
        elements = llistar_elements(app.config["RUTA_BD"])
        return render_template("index.html", elements=elements)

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
        return render_template("edit.html", element=element)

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
            return render_template("edit.html", element=element_form), 400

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
