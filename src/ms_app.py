import os
import sys
from pathlib import Path

# Permet executar: python3 src/ms_app.py
ARREL = Path(__file__).resolve().parent.parent
if str(ARREL) not in sys.path:
    sys.path.insert(0, str(ARREL))

from src.app import crear_app
from src.db import obtenir_ruta_bd

app = crear_app(os.environ.get("MEDIASHELF_DB"))


if __name__ == "__main__":
    ruta = obtenir_ruta_bd(os.environ.get("MEDIASHELF_DB"))
    print(f"MediaShelf iniciat. Base de dades: {ruta}")
    app.run(debug=True)
