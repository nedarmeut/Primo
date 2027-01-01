# Test di abbinamento — Stati e Capitali d'Asia

10 versioni diverse di un test di abbinamento Stati-Capitali (23 paesi asiatici),
pronte da stampare e somministrare.

## Contenuto

| Percorso | Descrizione |
|---|---|
| `PDF/` | 10 versioni del test in PDF, pronte per la stampa |
| `DOCX/` | Le stesse 10 versioni in Word, modificabili |
| `Soluzioni_Tutte_Le_Versioni.pdf` | Griglie di correzione per il docente, per ogni versione |
| `genera_test.py` | Script Python per rigenerare i file (richiede `reportlab` e `python-docx`) |

## Come funziona il test

- Colonna sinistra: **Stati** numerati da 1 a 23 (ordine casuale).
- Colonna destra: **Capitali** letterate da A a W (ordine casuale diverso in ogni versione).
- Lo studente scrive nella colonna centrale la lettera della capitale corretta per ogni stato.
- In fondo ad ogni foglio: box **"Risposte esatte: ____ / 23"** con spazio per voto e note.

In ogni versione entrambi gli ordinamenti sono mischiati in modo diverso e si è verificata
l'assenza di corrispondenze accidentali (nessuno stato appare accanto alla propria capitale).

## Rigenerare i file

```bash
pip install reportlab python-docx
python genera_test.py
```

I file vengono ricreati nella cartella `test_stati_capitali/` (PDF, DOCX e soluzioni).
Per modificare l'elenco dei paesi basta cambiare la lista `PAIRS` in cima allo script.
