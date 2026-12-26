#!/usr/bin/env python3
"""Estrae i dati degli interventi dai file markdown di Markor e li esporta
in un foglio di calcolo (XLSX) e in un CSV.

Uso:
    python3 md_to_sheet.py <cartella_file_md> [-o nome_output]

Esempio:
    python3 md_to_sheet.py ./esempi -o interventi
"""

import argparse
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

CAMPI = ["data", "cliente", "intervento", "ore", "materiale", "note"]
ETICHETTE = ["cliente", "intervento", "ore", "materiale", "note"]


def estrai_data(testo, nome_file):
    m = re.search(r"###\s*creata:\s*'([^']+)'", testo)
    sorgente = m.group(1) if m else nome_file
    for formato in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H%M%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(sorgente.strip(), formato).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Data non riconosciuta: {sorgente!r} (file {nome_file})")


def estrai_campi(testo):
    """Ogni etichetta e' su una riga sola; il valore e' il testo che segue,
    fino alla etichetta successiva. Puo' essere vuoto o multi-riga."""
    pattern = re.compile(
        r"^(" + "|".join(ETICHETTE) + r")\s*$\n(.*?)(?=^(?:"
        + "|".join(ETICHETTE) + r")\s*$|\Z)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    valori = {}
    for m in pattern.finditer(testo):
        etichetta = m.group(1).lower()
        valore = m.group(2).strip()
        valori[etichetta] = valore
    return valori


def parse_file(percorso):
    testo = percorso.read_text(encoding="utf-8")
    campi = estrai_campi(testo)
    mancanti = [c for c in ("cliente", "intervento") if not campi.get(c)]
    if mancanti:
        raise ValueError(f"Campi mancanti {mancanti} nel file {percorso.name}")
    ore_testo = campi.get("ore", "").strip().replace(",", ".")
    try:
        ore = float(ore_testo) if ore_testo else 0.0
    except ValueError:
        raise ValueError(f"Ore non valide {ore_testo!r} nel file {percorso.name}")
    return {
        "data": estrai_data(testo, percorso.stem),
        "cliente": campi.get("cliente", ""),
        "intervento": campi.get("intervento", ""),
        "ore": ore,
        "materiale": campi.get("materiale", ""),
        "note": campi.get("note", ""),
        "_file": percorso.name,
    }


def scrivi_csv(righe, percorso):
    with percorso.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CAMPI)
        writer.writeheader()
        for r in righe:
            writer.writerow({c: r[c] for c in CAMPI})


def scrivi_xlsx(righe, percorso):
    from openpyxl import Workbook
    from openpyxl.styles import Font

    wb = Workbook()
    ws = wb.active
    ws.title = "Interventi"
    ws.append(CAMPI)
    for cella in ws[1]:
        cella.font = Font(bold=True)
    for r in righe:
        ws.append([r[c] for c in CAMPI])
    for riga in ws.iter_rows(min_row=2, min_col=4, max_col=4):
        for cella in riga:
            cella.number_format = "0.00"
    larghezze = {"A": 12, "B": 20, "C": 30, "D": 8, "E": 24, "F": 40}
    for col, larg in larghezze.items():
        ws.column_dimensions[col].width = larg
    ws.freeze_panes = "A2"
    wb.save(percorso)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("cartella", type=Path, help="Cartella con i file .md")
    parser.add_argument("-o", "--output", default="interventi",
                        help="Nome base dei file di output (default: interventi)")
    args = parser.parse_args()

    file_md = sorted(args.cartella.glob("*.md"))
    if not file_md:
        sys.exit(f"Nessun file .md trovato in {args.cartella}")

    righe, errori = [], []
    for f in file_md:
        try:
            righe.append(parse_file(f))
        except ValueError as e:
            errori.append(str(e))
    righe.sort(key=lambda r: (r["data"], r["_file"]))

    for e in errori:
        print(f"ATTENZIONE: {e}", file=sys.stderr)
    if not righe:
        sys.exit("Nessun intervento valido estratto.")

    csv_path = args.output + ".csv"
    scrivi_csv(righe, Path(csv_path))
    print(f"Creato {csv_path} ({len(righe)} righe)")
    try:
        xlsx_path = args.output + ".xlsx"
        scrivi_xlsx(righe, Path(xlsx_path))
        print(f"Creato {xlsx_path} ({len(righe)} righe)")
    except ImportError:
        print("openpyxl non installato: salvo solo il CSV. "
              "Per il file XLSX esegui: pip install openpyxl")

    totale = sum(r["ore"] for r in righe)
    print(f"Totale ore: {totale:g}")


if __name__ == "__main__":
    main()
