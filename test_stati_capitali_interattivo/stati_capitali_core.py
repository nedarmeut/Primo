"""Dati e logica del test interattivo Stati e Capitali d'Asia."""

from dataclasses import dataclass
import random
import string

COPPIE = [
    ("Afghanistan", "Kabul"),
    ("Arabia Saudita", "Riyadh"),
    ("Armenia", "Erevan"),
    ("Azerbaigian", "Baku"),
    ("Bahrein", "Manama"),
    ("Bangladesh", "Dacca"),
    ("Bhutan", "Thimphu"),
    ("Brunei", "Bandar Seri Begawan"),
    ("Cambogia", "Phnom Penh"),
    ("Cina", "Pechino"),
    ("Corea del Nord", "Pyongyang"),
    ("Corea del Sud", "Seul"),
    ("Emirati Arabi Uniti", "Abu Dhabi"),
    ("Filippine", "Manila"),
    ("Georgia", "Tbilisi"),
    ("Giappone", "Tokyo"),
    ("Giordania", "Amman"),
    ("India", "New Delhi"),
    ("Indonesia", "Giacarta"),
    ("Iran", "Teheran"),
]

LETTERE = tuple(string.ascii_uppercase[:len(COPPIE)])
CAPITALE_PER_STATO = dict(COPPIE)


class TestIncompleto(ValueError):
    """Segnala che il punteggio non può essere calcolato."""


@dataclass(frozen=True)
class VersioneTest:
    stati: tuple
    capitali: tuple

    def capitale_corretta(self, stato):
        return CAPITALE_PER_STATO[stato]

    def lettera_corretta(self, stato):
        capitale = self.capitale_corretta(stato)
        return LETTERE[self.capitali.index(capitale)]

    def risposte_corrette(self):
        return tuple(self.lettera_corretta(stato) for stato in self.stati)


def nuova_versione(rng=None, precedente=None):
    rng = rng or random.Random()
    stati = [stato for stato, _ in COPPIE]
    capitali = [capitale for _, capitale in COPPIE]

    while True:
        rng.shuffle(stati)
        rng.shuffle(capitali)
        if any(
            CAPITALE_PER_STATO[stato] == capitale
            for stato, capitale in zip(stati, capitali)
        ):
            continue
        versione = VersioneTest(tuple(stati), tuple(capitali))
        if precedente is None or versione != precedente:
            return versione


def _normalizza_risposte(versione, risposte):
    if len(risposte) != len(versione.stati):
        raise TestIncompleto(
            f"Inserisci una risposta per ognuna delle {len(COPPIE)} righe. "
            "Il punteggio viene mostrato solo a test completato."
        )

    normalizzate = tuple(str(risposta).strip().upper() for risposta in risposte)
    if any(risposta not in LETTERE for risposta in normalizzate):
        raise TestIncompleto(
            f"Inserisci una lettera da {LETTERE[0]} a {LETTERE[-1]} "
            f"in ognuna delle {len(COPPIE)} righe. "
            "Il punteggio viene mostrato solo a test completato."
        )
    return normalizzate


def controlla_risposte(versione, risposte):
    normalizzate = _normalizza_risposte(versione, risposte)
    esiti = tuple(
        risposta == corretta
        for risposta, corretta in zip(normalizzate, versione.risposte_corrette())
    )
    return sum(esiti), esiti


def valuta_risposte(versione, risposte):
    punteggio, _esiti = controlla_risposte(versione, risposte)
    return punteggio
