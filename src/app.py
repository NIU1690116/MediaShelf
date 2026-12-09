import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

from src.db import (
    actualitzar_estat_element,
    inicialitzar_bd,
    inserir_element,
    llistar_elements,
    obtenir_element,
    obtenir_ruta_bd,
)
from src.models import ErrorValidacio, preparar_canvi_estat, preparar_element_per_creacio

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

    return app


app = crear_app(os.environ.get("MEDIASHELF_DB"))


if __name__ == "__main__":
    app.run(debug=True)
