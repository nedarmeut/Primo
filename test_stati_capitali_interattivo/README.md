# Test interattivo — Stati e Capitali d'Asia

Applicazione desktop con 20 Stati e Capitali d'Asia. Iraq, Israele e Kazakistan
sono esclusi. Funziona offline e usa solo la libreria standard di Python.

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
   dalle lettere **A-T**.
2. Nella colonna **LETTERA**, accanto a ogni Stato, scrivi la lettera della
   Capitale corretta. Sono accettate sia maiuscole sia minuscole.
3. Premi **Verifica risposte**.
   - Se manca anche una sola risposta, compare un avviso e **nessun punteggio**
     viene calcolato o mostrato.
   - Solo con tutte le 20 risposte valide compare **Risposte esatte: X / 20**.
   - Le risposte esatte sono evidenziate **in verde**, quelle errate **in rosso**.
   - Nella colonna **CAPITALE CORRETTA**, accanto a ogni Capitale mischiata,
     compare la Capitale effettiva dello Stato presente in quella riga.
4. Premi **Nuova versione casuale** per mischiare nuovamente entrambe le colonne,
   cancellare le risposte e azzerare il risultato.

Modificando una risposta dopo la verifica, il punteggio viene azzerato mentre
le evidenze colorate e le Capitali corrette vengono nascoste perché non sono più
riferite allo stato attuale del test.
Il mischiamento evita che uno Stato compaia sulla stessa riga della propria Capitale.

## File

- `test_stati_capitali_gui.pyw`: finestra grafica e interazione con il testando.
- `stati_capitali_core.py`: elenco delle coppie, mischiamento e controllo delle risposte.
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
