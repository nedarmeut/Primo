#!/usr/bin/env python3
"""Applicazione desktop per il test interattivo Stati e Capitali d'Asia.

Richiede Python 3 con Tkinter. Su Windows si può avviare con doppio clic
oppure con: py test_stati_capitali_gui.pyw
"""

import random

from stati_capitali_core import (
    COPPIE,
    LETTERE,
    TestIncompleto,
    controlla_risposte,
    nuova_versione,
)

TESTO_NEUTRO = "#1A3A5C"
SFONDO_NEUTRO = "#FFFFFF"
TESTO_CORRETTO = "#176B52"
SFONDO_CORRETTO = "#DDF3E4"
TESTO_ERRATO = "#A93226"
SFONDO_ERRATO = "#FCE4E0"


def avvia_gui():
    import tkinter as tk
    from tkinter import messagebox, ttk

    class App(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("Stati e Capitali d'Asia - Test interattivo")
            self.geometry("1120x740")
            self.minsize(940, 500)
            self.rng = random.Random()
            self.versione = None
            self.variabili = []
            self.campi = []
            self.etichette_correzione = []
            self._costruzione = False
            self._valida_comando = self.register(self._valida_lettera)
            self._costruisci_interfaccia()
            self.nuova_versione()

        def _costruisci_interfaccia(self):
            main = ttk.Frame(self, padding=12)
            main.pack(fill="both", expand=True)
            main.rowconfigure(2, weight=1)
            main.columnconfigure(0, weight=1)

            ttk.Label(
                main,
                text="STATI E CAPITALI D'ASIA",
                font=("Helvetica", 18, "bold"),
                foreground="#1E7A5A",
                anchor="center",
            ).grid(row=0, column=0, sticky="ew")
            ttk.Label(
                main,
                text=(
                    "Scrivi accanto a ogni Stato la lettera della Capitale corretta. "
                    f"Il punteggio sarà calcolato solo quando tutte le {len(COPPIE)} "
                    "risposte saranno presenti."
                ),
                wraplength=1060,
                justify="center",
                anchor="center",
            ).grid(row=1, column=0, sticky="ew", pady=(6, 0))

            contenitore = ttk.Frame(main)
            contenitore.grid(row=2, column=0, sticky="nsew", pady=10)
            contenitore.rowconfigure(0, weight=1)
            contenitore.columnconfigure(0, weight=1)

            self.canvas = tk.Canvas(
                contenitore,
                background="white",
                highlightbackground="#1E7A5A",
                highlightthickness=1,
            )
            barra = ttk.Scrollbar(
                contenitore, orient="vertical", command=self.canvas.yview
            )
            self.canvas.configure(yscrollcommand=barra.set)
            self.canvas.grid(row=0, column=0, sticky="nsew")
            barra.grid(row=0, column=1, sticky="ns")

            self.tabella = tk.Frame(self.canvas, background="white")
            self.finestra_tabella = self.canvas.create_window(
                (0, 0), window=self.tabella, anchor="nw"
            )
            self.tabella.bind("<Configure>", self._aggiorna_scroll)
            self.canvas.bind("<Configure>", self._aggiorna_larghezza)
            self.bind_all("<MouseWheel>", self._scorri)
            self.bind_all("<Button-4>", self._scorri)
            self.bind_all("<Button-5>", self._scorri)

            self.risultato_var = tk.StringVar()
            self.etichetta_risultato = ttk.Label(
                main,
                textvariable=self.risultato_var,
                font=("Helvetica", 12, "bold"),
                foreground="#1A3A5C",
                anchor="center",
            )
            self.etichetta_risultato.grid(row=3, column=0, sticky="ew", pady=(0, 8))

            pulsanti = ttk.Frame(main)
            pulsanti.grid(row=4, column=0)
            ttk.Button(
                pulsanti, text="Verifica risposte", command=self.verifica
            ).pack(side="left", padx=6)
            ttk.Button(
                pulsanti,
                text="Nuova versione casuale",
                command=self.nuova_versione,
            ).pack(side="left", padx=6)

        def _aggiorna_scroll(self, _event):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

        def _aggiorna_larghezza(self, event):
            self.canvas.itemconfigure(self.finestra_tabella, width=event.width)

        def _scorri(self, event):
            if getattr(event, "num", None) == 4:
                direzione = -1
            elif getattr(event, "num", None) == 5:
                direzione = 1
            elif abs(event.delta) >= 120:
                direzione = -int(event.delta / 120)
            elif event.delta:
                direzione = -1 if event.delta > 0 else 1
            else:
                return None
            self.canvas.yview_scroll(direzione, "units")
            return "break"

        def _valida_lettera(self, proposto):
            return proposto == "" or (
                len(proposto) == 1 and proposto.upper() in LETTERE
            )

        def _ripristina_verifica(self):
            for campo in self.campi:
                campo.configure(
                    foreground=TESTO_NEUTRO,
                    background=SFONDO_NEUTRO,
                )
            for etichetta in self.etichette_correzione:
                etichetta.configure(text="")

        def _risposta_modificata(self, *_args):
            if not self._costruzione:
                self._ripristina_verifica()
                self.risultato_var.set("")
                self.etichetta_risultato.configure(foreground=TESTO_NEUTRO)

        def _costruisci_tabella(self):
            for widget in self.tabella.winfo_children():
                widget.destroy()
            self.variabili = []
            self.campi = []
            self.etichette_correzione = []
            self.tabella.columnconfigure(1, weight=1)
            self.tabella.columnconfigure(3, weight=1)
            self.tabella.columnconfigure(4, weight=1)

            for colonna, testo in enumerate(
                ("N°", "STATO", "LETTERA", "CAPITALE", "CAPITALE CORRETTA")
            ):
                tk.Label(
                    self.tabella,
                    text=testo,
                    background="#1E7A5A",
                    foreground="white",
                    font=("Helvetica", 11, "bold"),
                    padx=10,
                    pady=7,
                ).grid(row=0, column=colonna, sticky="nsew")

            for indice, (stato, capitale) in enumerate(
                zip(self.versione.stati, self.versione.capitali), start=1
            ):
                sfondo = "#E8F5F0" if indice % 2 else "#FFFFFF"
                variabile = tk.StringVar()
                variabile.trace_add("write", self._risposta_modificata)
                self.variabili.append(variabile)

                tk.Label(
                    self.tabella,
                    text=str(indice),
                    background=sfondo,
                    width=5,
                    pady=5,
                ).grid(row=indice, column=0, sticky="nsew")
                tk.Label(
                    self.tabella,
                    text=stato,
                    background=sfondo,
                    anchor="w",
                    padx=10,
                    pady=5,
                ).grid(row=indice, column=1, sticky="nsew")

                campo = tk.Entry(
                    self.tabella,
                    textvariable=variabile,
                    justify="center",
                    width=8,
                    font=("Helvetica", 11),
                    foreground=TESTO_NEUTRO,
                    background=SFONDO_NEUTRO,
                    relief="solid",
                    borderwidth=1,
                    highlightthickness=1,
                    highlightbackground="#B7D8CB",
                    highlightcolor="#1E7A5A",
                    validate="key",
                    validatecommand=(self._valida_comando, "%P"),
                )
                campo.grid(row=indice, column=2, padx=14, pady=4)
                self.campi.append(campo)

                tk.Label(
                    self.tabella,
                    text=f"{LETTERE[indice - 1]})  {capitale}",
                    background=sfondo,
                    anchor="w",
                    padx=10,
                    pady=5,
                ).grid(row=indice, column=3, sticky="nsew")

                etichetta_correzione = tk.Label(
                    self.tabella,
                    text="",
                    background=sfondo,
                    foreground=TESTO_NEUTRO,
                    font=("Helvetica", 11, "bold"),
                    anchor="w",
                    padx=10,
                    pady=5,
                )
                etichetta_correzione.grid(
                    row=indice, column=4, sticky="nsew"
                )
                self.etichette_correzione.append(etichetta_correzione)

        def nuova_versione(self):
            self._costruzione = True
            self.versione = nuova_versione(self.rng, self.versione)
            self._costruisci_tabella()
            self._costruzione = False
            self.risultato_var.set(
                f"Compila tutte le {len(COPPIE)} righe; "
                "il punteggio apparirà qui."
            )
            self.etichetta_risultato.configure(foreground="#1A3A5C")
            self.canvas.yview_moveto(0)
            self.after_idle(self._focus_primo_campo)

        def _focus_primo_campo(self):
            if self.campi:
                self.campi[0].focus_set()

        def verifica(self):
            self._ripristina_verifica()
            risposte = [variabile.get() for variabile in self.variabili]
            try:
                punteggio, esiti = controlla_risposte(self.versione, risposte)
            except TestIncompleto as errore:
                self.risultato_var.set(
                    "Test incompleto: nessun punteggio calcolato."
                )
                self.etichetta_risultato.configure(foreground="#A33B3B")
                messagebox.showwarning(
                    "Test incompleto", str(errore), parent=self
                )
                return

            for campo, etichetta, stato, esito in zip(
                self.campi,
                self.etichette_correzione,
                self.versione.stati,
                esiti,
            ):
                if esito:
                    campo.configure(
                        foreground=TESTO_CORRETTO,
                        background=SFONDO_CORRETTO,
                    )
                else:
                    campo.configure(
                        foreground=TESTO_ERRATO,
                        background=SFONDO_ERRATO,
                    )
                etichetta.configure(
                    text=self.versione.capitale_corretta(stato)
                )

            self.risultato_var.set(
                f"Risposte esatte: {punteggio} / {len(COPPIE)}"
            )
            self.etichetta_risultato.configure(foreground="#1E7A5A")

    app = App()
    app.mainloop()


if __name__ == "__main__":
    avvia_gui()
