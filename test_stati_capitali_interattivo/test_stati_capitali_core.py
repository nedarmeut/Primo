import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from stati_capitali_core import (
    COPPIE,
    LETTERE,
    TestIncompleto,
    controlla_risposte,
    nuova_versione,
    valuta_risposte,
)


class TestNuovaVersione(unittest.TestCase):
    def test_elenco_contiene_20_coppie_senza_quelle_rimosse(self):
        rimosse = {
            ("Iraq", "Baghdad"),
            ("Israele", "Gerusalemme"),
            ("Kazakistan", "Nursultan"),
        }
        self.assertEqual(len(COPPIE), 20)
        self.assertTrue(rimosse.isdisjoint(COPPIE))

    def test_contiene_tutti_gli_stati_e_le_capitali(self):
        for seed in range(25):
            with self.subTest(seed=seed):
                versione = nuova_versione(random.Random(seed))
                self.assertEqual(len(versione.stati), len(COPPIE))
                self.assertEqual(len(versione.capitali), len(COPPIE))
                self.assertCountEqual(
                    versione.stati, [stato for stato, _ in COPPIE]
                )
                self.assertCountEqual(
                    versione.capitali, [capitale for _, capitale in COPPIE]
                )

    def test_capitale_corretta_corrisponde_allo_stato_della_riga(self):
        capitale_per_stato = dict(COPPIE)
        for seed in range(25):
            with self.subTest(seed=seed):
                versione = nuova_versione(random.Random(seed))
                for stato in versione.stati:
                    self.assertEqual(
                        versione.capitale_corretta(stato),
                        capitale_per_stato[stato],
                    )

    def test_nessuna_capitale_e_accanto_al_proprio_stato(self):
        capitale_per_stato = dict(COPPIE)
        for seed in range(100):
            with self.subTest(seed=seed):
                versione = nuova_versione(random.Random(seed))
                for stato, capitale in zip(versione.stati, versione.capitali):
                    self.assertNotEqual(capitale_per_stato[stato], capitale)

    def test_una_nuova_versione_e_diversa_dalla_precedente(self):
        rng = random.Random(7)
        precedente = nuova_versione(rng)
        successiva = nuova_versione(rng, precedente)
        self.assertNotEqual(precedente, successiva)


class TestValutazioneRisposte(unittest.TestCase):
    def setUp(self):
        self.versione = nuova_versione(random.Random(42))
        self.corrette = list(self.versione.risposte_corrette())

    def test_tutte_le_risposte_corrette(self):
        self.assertEqual(
            valuta_risposte(self.versione, self.corrette), len(COPPIE)
        )

    def test_tutte_le_risposte_errate(self):
        errate = [
            next(lettera for lettera in LETTERE if lettera != corretta)
            for corretta in self.corrette
        ]
        self.assertEqual(valuta_risposte(self.versione, errate), 0)

    def test_una_risposta_errata(self):
        risposte = self.corrette.copy()
        risposte[0] = next(
            lettera for lettera in LETTERE if lettera != risposte[0]
        )
        self.assertEqual(
            valuta_risposte(self.versione, risposte), len(COPPIE) - 1
        )

    def test_controllo_restituisce_gli_esiti_per_le_evidenze(self):
        risposte = self.corrette.copy()
        for indice in (0, 1):
            risposte[indice] = next(
                lettera for lettera in LETTERE if lettera != risposte[indice]
            )
        punteggio, esiti = controlla_risposte(self.versione, risposte)
        attesi = [True] * len(COPPIE)
        attesi[0] = False
        attesi[1] = False
        self.assertEqual(punteggio, len(COPPIE) - 2)
        self.assertEqual(esiti, tuple(attesi))

    def test_controllo_dettagliato_rifiuta_risposte_incomplete(self):
        risposte = self.corrette.copy()
        risposte[0] = ""
        with self.assertRaises(TestIncompleto):
            controlla_risposte(self.versione, risposte)

    def test_accetta_minuscole_e_spazi(self):
        risposte = [f"  {risposta.lower()}  " for risposta in self.corrette]
        self.assertEqual(
            valuta_risposte(self.versione, risposte), len(COPPIE)
        )

    def test_risposte_mancanti_non_producono_un_punteggio(self):
        risposte = self.corrette.copy()
        risposte[4] = ""
        with self.assertRaises(TestIncompleto):
            valuta_risposte(self.versione, risposte)

    def test_numero_di_risposte_errato_non_produce_un_punteggio(self):
        with self.assertRaises(TestIncompleto):
            valuta_risposte(self.versione, self.corrette[:-1])

    def test_lettera_non_valida_non_produce_un_punteggio(self):
        for valida in ("1", "Z", "AA"):
            with self.subTest(risposta=valida):
                risposte = self.corrette.copy()
                risposte[0] = valida
                with self.assertRaises(TestIncompleto):
                    valuta_risposte(self.versione, risposte)


if __name__ == "__main__":
    unittest.main()
