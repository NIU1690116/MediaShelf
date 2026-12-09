# AGENTS.md — Directives per a OpenCode

## Entorn i Stack Tècnic
- Llenguatge: Python 3.11+
- Backend Web: Flask amb plantilles Jinja2
- Persistència: SQLite3 amb el mòdul `sqlite3` de la llibreria estàndard (sense ORM)
- Frontend: HTML5, CSS, JS vanilla
- Proves: `pytest`
- Gestió de Dates: Mòdul estàndard `datetime` (`date.fromisoformat` / `date.today`) amb format estricte `YYYY-MM-DD`

## Comandes de Desenvolupament
- Executar aplicació: `python3 src/ms_app.py`
- Executar tots els tests: `python3 -m pytest tests`
- Executar un test concret: `python3 -m pytest tests/test_media_shelf.py`

## Convencions de Codi
- Estil: PEP8.
- Noms de fitxers i variables: `snake_case` per a mòduls Python, funcions, variables i columnes SQLite; `kebab-case` per a fitxers estàtics/plantilles si aplica.
- Idioma del codi i comentaris: Català (mantenir consistència en noms de variables).
- Si hi ha qualsevol error d'arguments, format o id inexistent, s'ha de mostrar un missatge d'error pertinent.

## Regles de Gestió de Tasques (`TASKS.md`)
1. Llegeix `TASKS.md` i identifica la següent tasca amb estat `[ ]`.
2. Canvia l'estat de la tasca actual a `[/]` abans d'iniciar la codificació.
3. Executa ÚNICAMENT una sola tasca per torn.
4. Verifica que el codi compleixi els requisits SOPHIST i els escenaris Gherkin de `SPECIFICATIONS.md`.
5. Quan estigui completada i verificada, canvia l'estat a `[x]`.
6. Atura't i demana confirmació a l'usuari abans de passar a la següent tasca.

## Restriccions de Desenvolupament
- No instal·lis llibreries externes ni afegeixis ORMs (com SQLAlchemy) fora de l'stack previst (`flask`, `pytest` i llibreria estàndard de Python).
- No modifiquis fitxers de configuració fora de `src/` i `test/`
- No facis `commit` de secrets, claus ni fitxers temporals o bases de dades de prova corruptes.



