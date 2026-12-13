# SPECIFICATIONS.md — MediaShelf_app (v1.0)

## 1. Visió General
Sistema **MediaShelf** (biblioteca personal de *hobbies*: llibres, còmics, pel·lícules i jocs).
És una aplicació web per centralitzar allò que l'usuari vol llegir, veure o jugar, distingint entre **pendent**, **en curs** i **acabat**, amb valoració d'1 a 10 només quan està acabat i gestió automàtica de la data de finalització.

- **Iteració 1 (Nucli MVP):** persistència en SQLite3, llistat d'elements, alta amb validacions i canvi ràpid d'estat des del llistat aplicant les regles de negoci de puntuació i data de finalització, amb proves `pytest`.
- **Iteració 2 (Manteniment complet del catàleg - CRUD):** edició completa d'elements existents (mantenint totes les validacions i regles de negoci), esborrat amb confirmació explícita i ampliació de proves automatitzades.
- **Iteració 3 (Descobriment, etiquetes i estadístiques):** cerca per títol o autor/creador, filtres combinables per tipus, estat i etiqueta, ordenació per nota, data de finalització o títol, etiquetes personalitzades i panell d'estadístiques.

---
## 2. User Stories (Històries d'Usuari)

### Iteració 1 (Nucli MVP)
- **US-01:** Com a usuari de MediaShelf, vull veure el llistat d'elements del meu catàleg per saber què tinc pendent, què estic fent ara i què ja he acabat.
- **US-02:** Com a usuari de MediaShelf, vull donar d'alta un nou element (llibre, còmic, pel·lícula o joc) amb títol, autor/creador, estat inicial i comentari opcional per registrar-lo al meu catàleg.
- **US-03:** Com a usuari de MediaShelf, vull canviar ràpidament l'estat d'un element des del llistat i puntuar-lo d'1 a 10 només quan estigui acabat, perquè la data de finalització i la puntuació reflecteixin el meu progrés real.

### Iteració 2 (Manteniment complet del catàleg)
- **US-04:** Com a usuari de MediaShelf, vull editar les dades d'un element existent per corregir errades o actualitzar-ne el comentari, l'estat i la puntuació.
- **US-05:** Com a usuari de MediaShelf, vull esborrar un element existent amb confirmació prèvia per mantenir el catàleg net i evitar pèrdues accidentals.

### Iteració 3 (Descobriment, etiquetes i estadístiques)
- **US-06:** Com a usuari de MediaShelf, vull cercar per títol o autor/creador i aplicar filtres combinables per tipus, estat i etiqueta per trobar ràpidament un element concret.
- **US-07:** Com a usuari de MediaShelf, vull ordenar el llistat per nota, data de finalització o títol per prioritzar o revisar el meu catàleg segons el criteri que m'interessi.
- **US-08:** Com a usuari de MediaShelf, vull assignar etiquetes personalitzades als elements i consultar un panell d'estadístiques per analitzar el meu ritme de consum i les notes mitjanes.

---

## 3. Models(Mermaid)
```mermaid
classDiagram
    class Element {
        +int id
        +string titol
        +string autor_creador
        +string tipus
        +string estat
        +int nota
        +string comentari
        +string data_finalitzacio
        +string creat_en
        +canviar_estat(nou_estat, nota)
        +validar()
    }

    class Etiqueta {
        +int id
        +string nom
    }

    Element "0..*" -- "0..*" Etiqueta : classifica amb
```

## 4. Requisits
Iteració 1 (Nucli MVP)

    RF-01: El sistema MediaShelf ha de ser capaç de persistir els elements del catàleg en una base de dades relacional SQLite3 gestionada mitjançant el mòdul sqlite3 sense utilitzar cap ORM.

    RF-02: Si la base de dades o la taula d'elements no existeix, el sistema MediaShelf ha de ser capaç de crear l'esquema necessari automàticament abans d'atendre operacions de lectura o escriptura.

    RF-03: El sistema MediaShelf ha de proveir a l'usuari la capacitat de visualitzar el llistat d'elements registrats mostrant títol, autor/creador, tipus, estat, nota (quan n'hi hagi) i comentari opcional.

    RF-04: El sistema MediaShelf ha de proveir a l'usuari la capacitat de crear un nou element exigint títol, autor/creador, tipus i estat vàlids, i rebutjant registres amb camps obligatoris buits o invàlids.

    RF-05: Si no s'indica un estat inicial en crear un element, el sistema MediaShelf ha d'assignar per defecte l'estat 'pendent'.

    RF-06: El sistema MediaShelf ha de proveir a l'usuari la capacitat de canviar l'estat d'un element des del llistat entre 'pendent', 'en_curs' i 'acabat'.

    RF-07: Si un element no està en estat 'acabat', el sistema MediaShelf ha d'impedir assignar-li o mantenir-li una nota (nota ha de ser NULL).

    RF-08: Si un element passa a l'estat 'acabat', el sistema MediaShelf ha de registrar automàticament la data de finalització (YYYY-MM-DD) i permetre assignar una nota entera entre 1 i 10 (ambdós inclosos).

    RF-09: Si un element en estat 'acabat' o 'en_curs' torna a l'estat 'pendent', el sistema MediaShelf ha d'esborrar la nota (NULL) i esborrar la data de finalització (NULL).

    RNF-01: El sistema MediaShelf ha de ser capaç d'executar la seva suite de proves automatitzades amb pytest de manera aïllada i reproduïble.

Iteració 2 (Manteniment complet del catàleg)

    RF-10: El sistema MediaShelf ha de proveir a l'usuari la capacitat d'editar els camps d'un element existent (títol, autor/creador, tipus, estat, nota i comentari) aplicant les mateixes regles de validació i negoci que l'alta i el canvi d'estat.

    RF-11: Si l'usuari confirma l'esborrat d'un element existent, el sistema MediaShelf ha d'eliminar el registre del catàleg.

Iteració 3 (Descobriment, etiquetes i estadístiques)

    RF-12: El sistema MediaShelf ha de proveir a l'usuari la capacitat de cercar elements per coincidència parcial (insensible a majúscules/minúscules) en el títol o en l'autor/creador.

    RF-13: El sistema MediaShelf ha de proveir a l'usuari la capacitat d'aplicar filtres combinables per tipus, estat i etiqueta sobre el catàleg.

    RF-14: El sistema MediaShelf ha de proveir a l'usuari la capacitat d'ordenar els elements resultants per nota, data de finalització o títol.

    RF-15: El sistema MediaShelf ha de proveir a l'usuari la capacitat d'assignar i gestionar etiquetes personalitzades per als elements del catàleg.

    RF-16: El sistema MediaShelf ha de proveir a l'usuari la capacitat de consultar un panell d'estadístiques amb el recompte d'elements acabats per mes i la nota mitjana per tipus d'element.

    RF-17: Si la base de dades d'elements està buida en executar el script de dades inicials (`src/seed.py`), el sistema MediaShelf ha de carregar un conjunt predefinit de 10 elements de demostració (amb diversos tipus, estats, notes, dates de finalització i etiquetes) respectant totes les regles de negoci.

## 5. Criteris d’acceptació i proves (Gherkin scenarios)
Iteració 1 (Nucli MVP)
GS-01: Alta vàlida d'un element pendent
    Atès que la base de dades està inicialitzada i sense elements
    Quan l'usuari dona d'alta un element amb títol "Dune", autor "Frank Herbert", tipus "llibre", estat "pendent" i comentari "Edició rústica"
    Aleshores l'element queda desat a SQLite3 amb estat "pendent", sense nota (NULL) i sense data de finalització (NULL)
    I apareix al llistat de la biblioteca.

GS-02: Rebuig d'alta amb camps obligatoris buits
    Atès que l'usuari es troba al formulari de creació d'un nou element
    Quan envia el formulari amb el títol buit o sense tipus vàlid
    Aleshores el sistema rebutja la creació i mostra un missatge d'error descriptiu
    I no s'insereix cap registre nou a la taula d'elements.

GS-03: Regla de negoci — només es pot puntuar un element acabat
    Atès que existeix un element en estat "pendent" o "en_curs"
    Quan l'usuari intenta assignar-li una nota 8 mantenint-lo en estat "en_curs" o "pendent"
    Aleshores el sistema impedeix assignar la nota i manté el camp de nota buit (NULL).

GS-04: Transició a "acabat" amb data automàtica i nota vàlida
    Atès que existeix l'element "Hollow Knight" en estat "en_curs" sense data de finalització
    Quan l'usuari canvia el seu estat a "acabat" i li assigna la nota 9
    Aleshores l'element passa a estat "acabat", conserva la nota 9 i registra automàticament la data de finalització actual (YYYY-MM-DD).

GS-05: Retorn a "pendent" esborra nota i data de finalització
    Atès que existeix un element en estat "acabat" amb nota 8 i data de finalització "2026-10-15"
    Quan l'usuari canvia el seu estat a "pendent"
    Aleshores l'estat passa a "pendent", la nota queda buida (NULL) i la data de finalització queda buida (NULL).

Iteració 2 (Manteniment complet del catàleg)
GS-06: Edició d'un element existent
    Atès que existeix l'element "Dune" amb comentari inicial
    Quan l'usuari modifica el seu títol, autor o comentari i desa els canvis
    Aleshores les dades actualitzades es persisteixen a SQLite3 i es mostren al llistat.

GS-07: Esborrat d'un element amb confirmació
    Atès que existeix l'element "Dune" al catàleg
    Quan l'usuari confirma l'esborrat de l'element
    Aleshores l'element s'elimina de la base de dades i deixa de mostrar-se al llistat.

Iteració 3 (Descobriment, etiquetes i estadístiques)
GS-08: Cerca i filtres combinables
    Atès que el catàleg conté llibres, còmics, pel·lícules i jocs en diferents estats i etiquetes
    Quan l'usuari cerca "dune" i filtra per estat "acabat" i etiqueta "ciència-ficció
    Aleshores el llistat mostra únicament els elements que compleixen simultàniament els criteris seleccionats.

GS-09: Ordenació del catàleg
    Atès que existeixen diversos elements acabats amb notes 7, 9 i 10
    Quan l'usuari selecciona ordenar per "nota" descendent
    Aleshores els elements es mostren ordenats de major a menor nota.

GS-10: Etiquetes personalitzades i panell d'estadístiques
    Atès que l'usuari ha assignat etiquetes (com "recomanat" o "retro") i té elements acabats de diferents tipus
    Quan accedeix a la vista d'estadístiques
    Aleshores visualitza el recompte d'elements acabats per mes i les notes mitjanes per tipus.

GS-11: Precàrrega de dades de demostració sobre catàleg buit
    Atès que la base de dades SQLite3 està inicialitzada i sense elements
    Quan s'executa el script de precàrrega `python3 src/seed.py`
    Aleshores s'insereixen 10 elements variats (llibres, còmics, pel·lícules i jocs) amb les seves etiquetes corresponents
    I  tots els elements en estat `"pendent"` o `"en_curs"` mantenen la nota i la data de finalització buides (`NULL`), mentre que els `"acabat"` tenen nota entre `1` i `10` i data de finalització informada
    I si es torna a executar el script amb dades ja existents, no es dupliquen els registres.