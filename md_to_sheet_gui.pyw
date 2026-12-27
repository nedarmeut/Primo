#!/usr/bin/env python3
"""Versione con finestra grafica (GUI) di md_to_sheet.py.

Estrae gli interventi dai file markdown di Markor e li esporta in un foglio
di calcolo (XLSX e CSV), con scelta della cartella, del file di output e
della modalita' (aggiunta al foglio esistente oppure creazione di un nuovo
foglio). Al termine mostra un riepilogo chiaro delle modifiche apportate.

Requisiti: Python 3 con Tkinter (incluso di serie in Python per Windows).
Per il file XLSX serve openpyxl:  py -m pip install openpyxl
Senza openpyxl viene prodotto solo il CSV.

Avvio:  doppio clic sul file, oppure  py md_to_sheet_gui.py
"""

import argparse
import csv
import re
import sys
import traceback
from datetime import datetime
from pathlib import Path

CAMPI = ["data", "cliente", "intervento", "ore", "materiale", "note"]
ETICHETTE = ["cliente", "intervento", "ore", "materiale", "note"]


# ---------------------------------------------------------------- motore
# Le funzioni qui sotto sono le stesse della versione a riga di comando
# gia' testata: estrazione, anti-duplicato, lettura e scrittura dei file.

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
    pattern = re.compile(
        r"^(" + "|".join(ETICHETTE) + r")\s*$\n(.*?)(?=^(?:"
        + "|".join(ETICHETTE) + r")\s*$|\Z)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    valori = {}
    for m in pattern.finditer(testo):
        etichetta = m.group(1).lower()
        valori[etichetta] = m.group(2).strip()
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


def normalizza_riga(valori):
    riga = {}
    for i, campo in enumerate(CAMPI):
        v = valori[i] if i < len(valori) else None
        if v is None:
            v = ""
        if campo == "data" and isinstance(v, datetime):
            v = v.strftime("%Y-%m-%d")
        riga[campo] = v
    ore = riga["ore"]
    if ore == "":
        riga["ore"] = 0.0
    elif not isinstance(ore, float):
        riga["ore"] = float(str(ore).replace(",", "."))
    for campo in ("data", "cliente", "intervento", "materiale", "note"):
        riga[campo] = str(riga[campo]).strip()
    return riga


def chiave(riga):
    return tuple(riga[c] for c in CAMPI)


def leggi_esistenti(xlsx_path, csv_path):
    if xlsx_path.exists():
        from openpyxl import load_workbook
        wb = load_workbook(xlsx_path)
        ws = wb.active
        righe = []
        for val in ws.iter_rows(min_row=2, values_only=True):
            if val is None or all(v is None for v in val):
                continue
            righe.append(normalizza_riga(list(val)))
        return righe, xlsx_path.name
    if csv_path.exists():
        with csv_path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            next(reader, None)
            return [normalizza_riga(row) for row in reader if row], csv_path.name
    return [], None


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


def format_ore(valore):
    return f"{valore:g}".replace(".", ",")


def elabora_interventi(cartella_md, output_base, riscrivi=False):
    """Esegue tutta l'elaborazione e restituisce un dizionario con l'esito.
    Solleva ValueError se non c'e' nulla da elaborare."""
    cartella_md = Path(cartella_md)
    if not cartella_md.is_dir():
        raise ValueError(f"La cartella non esiste: {cartella_md}")

    file_md = sorted(cartella_md.glob("*.md"))
    if not file_md:
        raise ValueError(f"Nessun file .md trovato in {cartella_md}")

    righe, errori = [], []
    for f in file_md:
        try:
            righe.append(parse_file(f))
        except ValueError as e:
            errori.append(str(e))
    if not righe:
        raise ValueError("Nessun intervento valido estratto.\n" + "\n".join(errori))

    xlsx_path = Path(str(output_base) + ".xlsx")
    csv_path = Path(str(output_base) + ".csv")

    esistenti, fonte = ([], None) if riscrivi else leggi_esistenti(xlsx_path, csv_path)

    viste = {chiave(r) for r in esistenti}
    da_aggiungere = []
    for r in righe:
        k = chiave(r)
        if k in viste:
            continue
        viste.add(k)
        da_aggiungere.append(r)

    tutte = esistenti + da_aggiungere
    tutte.sort(key=lambda r: (r["data"], r["cliente"], r["intervento"]))

    scrivi_csv(tutte, csv_path)
    xlsx_ok = True
    try:
        scrivi_xlsx(tutte, xlsx_path)
    except ImportError:
        xlsx_ok = False

    return {
        "file_trovati": len(file_md),
        "errori": errori,
        "letto_da": fonte,
        "righe_esistenti": len(esistenti),
        "aggiunte": len(da_aggiungere),
        "saltate": len(righe) - len(da_aggiungere),
        "totale_righe": len(tutte),
        "totale_ore": sum(float(r["ore"]) for r in tutte),
        "xlsx_path": xlsx_path if xlsx_ok else None,
        "csv_path": csv_path,
    }


# ---------------------------------------------------------------- GUI

def avvia_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    class App(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("Interventi Markor -> Foglio di calcolo")
            self.geometry("760x540")
            self.minsize(680, 480)

            self.var_md = tk.StringVar()
            self.var_output = tk.StringVar()
            self.var_modo = tk.StringVar(value="aggiungi")

            main = ttk.Frame(self, padding=12)
            main.pack(fill="both", expand=True)
            main.columnconfigure(1, weight=1)
            main.rowconfigure(4, weight=1)

            ttk.Label(main, text="Cartella con i file .md (Markor):").grid(
                row=0, column=0, sticky="w", pady=4)
            ttk.Entry(main, textvariable=self.var_md).grid(
                row=0, column=1, sticky="ew", padx=6, pady=4)
            ttk.Button(main, text="Sfoglia...", command=self.scegli_cartella_md).grid(
                row=0, column=2, pady=4)

            ttk.Label(main, text="File di output (nome base):").grid(
                row=1, column=0, sticky="w", pady=4)
            ttk.Entry(main, textvariable=self.var_output).grid(
                row=1, column=1, sticky="ew", padx=6, pady=4)
            ttk.Button(main, text="Sfoglia...", command=self.scegli_output).grid(
                row=1, column=2, pady=4)

            ttk.Label(main, text="Modalita':").grid(row=2, column=0, sticky="w", pady=4)
            modulo = ttk.Frame(main)
            modulo.grid(row=2, column=1, columnspan=2, sticky="w", padx=6)
            ttk.Radiobutton(
                modulo, text="Aggiungi al foglio esistente (evita i duplicati)",
                variable=self.var_modo, value="aggiungi").pack(anchor="w")
            ttk.Radiobutton(
                modulo, text="Crea un nuovo foglio (ignora il precedente)",
                variable=self.var_modo, value="nuovo").pack(anchor="w")

            ttk.Button(main, text="Elabora", command=self.avvia).grid(
                row=3, column=0, columnspan=3, pady=10)

            frame_log = ttk.Frame(main)
            frame_log.grid(row=4, column=0, columnspan=3, sticky="nsew")
            frame_log.rowconfigure(0, weight=1)
            frame_log.columnconfigure(0, weight=1)
            self.log_text = tk.Text(frame_log, wrap="word", state="disabled", height=14)
            scroll = ttk.Scrollbar(frame_log, command=self.log_text.yview)
            self.log_text.configure(yscrollcommand=scroll.set)
            self.log_text.grid(row=0, column=0, sticky="nsew")
            scroll.grid(row=0, column=1, sticky="ns")

        def log(self, messaggio):
            self.log_text.configure(state="normal")
            self.log_text.insert("end", messaggio + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
            self.update_idletasks()

        def scegli_cartella_md(self):
            cartella = filedialog.askdirectory(title="Scegli la cartella con i file .md")
            if cartella:
                self.var_md.set(cartella)
                self.var_output.set(str(Path(cartella) / "interventi"))

        def scegli_output(self):
            file = filedialog.asksaveasfilename(
                title="Scegli il file di output",
                defaultextension=".xlsx",
                initialfile="interventi.xlsx",
                filetypes=[("Foglio Excel", "*.xlsx")])
            if file:
                self.var_output.set(str(Path(file).with_suffix("")))

        def avvia(self):
            self.log_text.configure(state="normal")
            self.log_text.delete("1.0", "end")
            self.log_text.configure(state="disabled")

            cartella = self.var_md.get().strip()
            output = self.var_output.get().strip()
            if not cartella or not output:
                messagebox.showwarning(
                    "Dati mancanti",
                    "Scegli la cartella dei file .md e il file di output.")
                return

            riscrivi = self.var_modo.get() == "nuovo"
            self.log(f"Cartella file .md: {cartella}")
            self.log(f"Output: {output}.xlsx / .csv")
            self.log("Modalita': " + ("nuovo foglio" if riscrivi
                                       else "aggiunta al foglio esistente"))
            self.log("")

            try:
                esito = elabora_interventi(cartella, output, riscrivi=riscrivi)
            except ValueError as e:
                self.log(f"ERRORE: {e}")
                messagebox.showerror("Elaborazione non riuscita", str(e))
                return
            except PermissionError as e:
                msg = (f"Impossibile salvare il file: {e}\n\n"
                       "Se il foglio e' aperto in Excel o Calc, chiudilo e riprova.")
                self.log("ERRORE: " + msg)
                messagebox.showerror("File in uso", msg)
                return
            except Exception:
                dettagli = traceback.format_exc()
                self.log(dettagli)
                messagebox.showerror(
                    "Errore inatteso",
                    "vedi il dettaglio nella finestra. " + dettagli.splitlines()[-1])
                return

            if esito["letto_da"]:
                self.log(f"Foglio esistente letto da {esito['letto_da']}: "
                         f"{esito['righe_esistenti']} righe")
            self.log(f"File .md trovati: {esito['file_trovati']}")
            for errore in esito["errori"]:
                self.log(f"ATTENZIONE: {errore}")
            self.log("")
            self.log(f"Interventi nuovi aggiunti: {esito['aggiunte']}")
            self.log(f"Gia' presenti (saltati): {esito['saltate']}")
            self.log(f"Righe totali nel foglio: {esito['totale_righe']}")
            self.log(f"Totale ore: {format_ore(esito['totale_ore'])}")
            self.log("")
            self.log(f"Salvato: {esito['csv_path']}")
            if esito["xlsx_path"]:
                self.log(f"Salvato: {esito['xlsx_path']}")
            else:
                self.log("XLSX non creato: manca openpyxl (py -m pip install openpyxl). "
                         "E' stato salvato solo il CSV.")

            riepilogo = (
                f"Interventi nuovi aggiunti: {esito['aggiunte']}\n"
                f"Gia' presenti (saltati): {esito['saltate']}\n"
                f"Righe totali nel foglio: {esito['totale_righe']}\n"
                f"Totale ore: {format_ore(esito['totale_ore'])}"
            )
            if esito["errori"]:
                riepilogo += f"\n\nFile scartati: {len(esito['errori'])} (vedi dettaglio)"
                messagebox.showwarning("Completato con avvisi", riepilogo)
            else:
                messagebox.showinfo("Elaborazione completata", riepilogo)

    app = App()
    app.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cli", action="store_true",
                        help="usa la riga di comando invece della finestra grafica")
    parser.add_argument("cartella", nargs="?", type=Path)
    parser.add_argument("-o", "--output", default="interventi")
    parser.add_argument("--riscrivi", action="store_true")
    args = parser.parse_args()

    if args.cli or args.cartella:
        if not args.cartella:
            parser.error("con --cli indica anche la cartella dei file .md")
        esito = elabora_interventi(args.cartella, args.output, riscrivi=args.riscrivi)
        for errore in esito["errori"]:
            print(f"ATTENZIONE: {errore}", file=sys.stderr)
        print(f"Interventi nuovi aggiunti: {esito['aggiunte']}; "
              f"gia' presenti (saltati): {esito['saltate']}; "
              f"totale nel foglio: {esito['totale_righe']}")
        print(f"Totale ore: {format_ore(esito['totale_ore'])}")
        print(f"Salvato: {esito['csv_path']}")
        if esito["xlsx_path"]:
            print(f"Salvato: {esito['xlsx_path']}")
    else:
        avvia_gui()


if __name__ == "__main__":
    main()