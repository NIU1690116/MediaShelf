# TASKS.md 


## Increment 1: Nucli MVP
**Objectiu:** Tenir una aplicació web Flask funcional connectada a SQLite3 (sense ORM) que permeti llistar elements, donar-ne d'alta amb validacions i canviar ràpidament d'estat aplicant les regles de negoci de puntuació i data de finalització.

### Tasques d'Execució:
- [x] Tasca 1.1: Crear l'estructura base de directoris (`src/`, `templates/`, `static/`, `data/`, `tests/`) i configurar la connexió i inicialització automàtica de la taula `elements` a SQLite3 (`src/db.py`). (Requisits RF-01, RF-02)
- [x] Tasca 1.2: Implementar el model i la lògica de negoci d'`Element` a `src/models.py` (validació de camps obligatoris, regla de nota `1..10` només si `estat == 'acabat'`, assignació automàtica de `data_finalitzacio` en passar a `'acabat'` i neteja de `nota` i `data_finalitzacio` en tornar a `'pendent'`). (Requisits RF-04, RF-05, RF-07, RF-08, RF-09)
- [x] Tasca 1.3: Desenvolupar les rutes Flask (`src/app.py`) i les plantilles HTML/CSS (`templates/base.html`, `templates/index.html`, `static/style.css`) per visualitzar el llistat d'elements, donar-ne d'alta de nous i canviar ràpidament d'estat des del llistat. (Requisits RF-03, RF-04, RF-05, RF-06)
- [x] Tasca 1.4: Crear la suite de proves `pytest` a `tests/test_iteracio1.py` cobrint els escenaris `GS-01`, `GS-02`, `GS-03`, `GS-04` i `GS-05` sobre una base de dades temporal aïllada. (Requisit RNF-01; Escenaris GS-01 a GS-05)
- [x] Tasca 1.5: Executar tots els tests (`python3 -m pytest tests`) i validar manualment el flux de la Iteració 1 abans de fer el commit `feat: Iteracio 1 completada`.


## Increment 2: Manteniment Complet del Catàleg (CRUD)
**Objectiu:** Permetre l'edició completa de qualsevol element existent i el seu esborrat amb confirmació prèvia, mantenint intactes les regles de negoci i la cobertura de proves.

### Tasques d'Execució:
- [x] Tasca 2.1: Implementar la lògica de consulta individual i actualització completa d'un element a `src/models.py` i `src/db.py`, garantint que s'apliquen les mateixes validacions i regles de nota/data que a l'alta i al canvi d'estat. (Requisit RF-10)
- [x] Tasca 2.2: Afegir la ruta i vista/formulari d'edició a `src/app.py` i `templates/edit.html` (o formulari integrat a `templates/index.html`) per modificar títol, autor/creador, tipus, estat, nota i comentari. (Requisit RF-10)
- [x] Tasca 2.3: Implementar l'eliminació d'elements a `src/db.py` i `src/app.py` amb confirmació explícita a la interfície (`templates/index.html` / `static/app.js`). (Requisit RF-11)
- [x] Tasca 2.4: Afegir els tests d'edició, esborrat amb confirmació i casos límit de regles de negoci a `tests/test_iteracio2.py` segons els escenaris `GS-06` i `GS-07`, i validar tota la suite (`python3 -m pytest tests`) abans del commit `feat: Iteracio 2 completada`. (Escenaris GS-06, GS-07)


## Increment 3: Descobriment, Etiquetes i Estadístiques
**Objectiu:** Incorporar cerca, filtres combinables, ordenació, etiquetes personalitzades i un panell d'estadístiques perquè l'aplicació s'ajusti completament a l'esboç funcional de MediaShelf.

### Tasques d'Execució:
- [x] Tasca 3.1: Ampliar l'esquema SQLite3 (`src/db.py`) amb les taules `etiquetes` i `element_etiqueta` (relació N:M) i adaptar l'alta i l'edició d'elements per assignar i gestionar etiquetes personalitzades. (Requisit RF-15)
- [x] Tasca 3.2: Implementar a `src/db.py` i `src/app.py` la cerca per títol o autor/creador, els filtres combinables per tipus, estat i etiqueta, i l'ordenació per nota, data de finalització o títol, integrant la barra de filtres a `templates/index.html`. (Requisits RF-12, RF-13, RF-14)
- [x] Tasca 3.3: Implementar el càlcul d'estadístiques (recompte d'elements acabats per mes i nota mitjana per tipus d'element) i la vista/panell d'estadístiques (`templates/estadistiques.html` i enllaç de navegació). (Requisit RF-16)
- [x] Tasca 3.4: Crear els tests d'integració a `tests/test_iteracio3.py` per als escenaris `GS-08`, `GS-09` i `GS-10`, executar `python3 -m pytest tests` complet i tancar amb el commit `feat: Iteracio 3 completada`. (Escenaris GS-08, GS-09, GS-10)

- [x] Tasca 3.5: Implementar el script idempotent `src/seed.py` per poblar la base de dades buida amb 10 elements de demostració (llibres, còmics, pel·lícules, jocs, etiquetes i dates en diferents mesos) i verificar l'escenari `GS-11` amb `pytest`. (Requisit RF-17; Escenari GS-11)