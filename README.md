markdown to xls

## 1. Installa Python (una volta sola)

- **Windows**: scarica Python da [python.org/downloads](https://www.python.org/downloads/) e durante l'installazione **spunta la casella "Add python.exe to PATH"** (fondamentale). I comandi qui sotto useranno `py`, che su Windows è il modo corretto di richiamarlo.
- **Mac/Linux**: Python di solito c'è già; usa `python3` al posto di `py` in tutti i comandi.

Verifica aprendo il Terminale (su Windows: menu Start → digita `cmd` → Invio) e scrivendo:

```
py --version
```

Deve rispondere con la versione, es. `Python 3.12.x`.

## 2. Crea il file dello script

1. Crea una cartella di lavoro, es. `C:\interventi` (o `Documenti/interventi` su Mac).
2. Apri **Blocco note** (Notepad), incolla **tout** il codice qui sotto.
3. Salva come `md_to_sheet.py` dentro quella cartella: in Notepad imposta "Salva come → Tutti i file (*.*)" e codifica **UTF-8**, altrimenti rischi che diventi `md_to_sheet.py.txt`.

```python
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
```

Ho rimosso solo i commenti decorativi dal codice testato: la logica è identica.

## 3. Installa la libreria per il file Excel (una volta sola)

Nel terminale:

```
py -m pip install openpyxl
```

Senza questo passaggio lo script funziona comunque, ma produce **solo il CSV** (che Excel e Calc aprono benissimo lo stesso).

## 4. Porta i file Markor sul PC

Crea una sottocartella, es. `C:\interventi\markor`, e copiaci dentro i file `.md` esportati da Markor (collegando il telefono via USB, o dalla cartella dove li sincronizzi). Puoi metterne quanti vuoi: lo script li elabora **tutti**.

## 5. Genera il foglio di calcolo

Nel terminale:

```
cd C:\interventi
py md_to_sheet.py markor -o interventi
```

Ottieni nella stessa cartella:

- **`interventi.xlsx`** — da aprire direttamente in Excel o LibreOffice Calc: intestazioni in grassetto, colonne dimensionate, ore in formato numerico (così puoi fare somme e totale), riga di intestazione bloccata;
- **`interventi.csv`** — versione universale, importabile ovunque.

L'output mi ha dato, sui tuoi esempi, `3 righe` e `Totale ore: 5.5`: se i conti tornano, tout funziona.

## Note pratiche

- **File con dati mancanti** (es. senza data o senza cliente): lo script **non si blocca**, li salta e ti stampa `ATTENZIONE: ...` così te ne accorgi.
- **Ore con la virgola** (`2,5`) e testi su più righe in note/materiale sono gestiti.
- **La data** viene letta dal campo `### creata:`; se manca, dal nome del file.
- Per **aggiungere nuovi interventi** nel tempo: butta i nuovi `.md` nella cartella `markor` e rilancia il comando. Se preferisci un file che si **accresce** senza duplicare le righe già esportate, dimmelo: si può fare una versione che legge lo `interventi.xlsx` esistente e aggiunge solo i file nuovi.
Come si usa

    Salva il codice qui sotto come md_to_sheet_gui.py (Blocco note → Salva come → Tutti i file, UTF-8), nella stessa cartella dello script precedente.
    Avvialo con doppio clic oppure py md_to_sheet_gui.py. Si apre una finestra con:
        cartella dei file .md (pulsante Sfoglia: quando la scegli, il campo output si compila da solo con interventi nella stessa cartella);
        file di output (nome base, modificabile: produce .xlsx e .csv);
        modalità: Aggiungi al foglio esistente (evita i duplicati) oppure Crea un nuovo foglio (ignora il precedente) — è la scelta che ti interessava;
        pulsante Elabora e, sotto, il dettaglio delle operazioni; a fine lavoro un messaggio di riepilogo: quanti aggiunti, quanti saltati, righe totali, ore complessive, file salvati.
    Se il foglio è aperto in Excel mentre elabori, ottieni un avviso chiaro «chiudilo e riprova» invece di un errore criptico.
    Consiglio: per evitare la finestra nera del terminale dietro la GUI, fai una copia del file rinominandola md_to_sheet_gui.pyw e usa quella per il doppio clic.
