# Test interattivo — Stati e Capitali d'Asia

Applicazione desktop con gli stessi 23 Stati e Capitali dei test stampabili.
Funziona offline e usa solo la libreria standard di Python.

## Avvio

Requisito: **Python 3 con Tkinter**. Nei pacchetti Python scaricati da python.org
per Windows, Tkinter è normalmente già incluso.

- **Windows**: doppio clic su `test_stati_capitali_gui.pyw`, oppure eseguire
  `py test_stati_capitali_gui.pyw` nella cartella.
- **macOS/Linux**: eseguire `python3 test_stati_capitali_gui.pyw`.
  Su alcune distribuzioni Linux Tkinter va installato con il pacchetto di sistema
  `python3-tk`.

## Uso

1. All'avvio Stati e Capitali sono già mischiati. Le Capitali sono identificate
   dalle lettere **A-W**.
2. Nella colonna **LETTERA**, accanto a ogni Stato, scrivi la lettera della
   Capitale corretta. Sono accettate sia maiuscole sia minuscole.
3. Premi **Verifica risposte**.
   - Se manca anche una sola risposta, compare un avviso e **nessun punteggio**
     viene calcolato o mostrato.
   - Solo con tutte le 23 risposte valide compare **Risposte esatte: X / 23**.
4. Premi **Nuova versione casuale** per mischiare nuovamente entrambe le colonne,
   cancellare le risposte e azzerare il risultato.

Modificando una risposta dopo la verifica, il punteggio precedente viene nascosto
perché non è più riferito allo stato attuale del test. Come nei test stampabili,
il mischiamento evita che uno Stato compaia sulla stessa riga della propria Capitale.

## File

- `test_stati_capitali_gui.pyw`: finestra grafica e interazione con il testando.
- `stati_capitali_core.py`: elenco delle coppie, mischiamento e calcolo del punteggio.
- `test_stati_capitali_core.py`: test automatici della logica.

Per modificare Stati o Capitali, aggiorna la lista `COPPIE` in
`stati_capitali_core.py`.

## Test automatici

Dalla cartella eseguire:

```bash
python3 -m unittest -v test_stati_capitali_core.py
```

Su Windows, se si usa il comando `py`:

```bash
py -m unittest -v test_stati_capitali_core.py
```
