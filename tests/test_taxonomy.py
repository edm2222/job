"""Unit tests for multilingual DE/FR/IT physician taxonomy and exclusions."""

import unittest
from src.taxonomy import (
    classify_posting,
    classify_career_level,
    classify_employer_type,
    detect_language,
)


class TestTaxonomy(unittest.TestCase):
    def test_german_physicians(self):
        cases = [
            ("Assistenzarzt (m/w/d) Innere Medizin / Kardiologie", "", "internal medicine", "resident"),
            ("Oberärztin / Oberarzt Gefäßchirurgie", "", "general & visceral surgery", "attending"),
            ("Facharzt für Anästhesiologie und Intensivmedizin (m/w/d)", "", "anesthesia & icu", "specialist"),
            ("Chefarzt (m/w/d) Psychiatrie und Psychotherapie", "", "psychiatry", "chief"),
            ("Assistenzärztin Neuroradiologie", "", "radiology & nuclear", "resident"),
            ("Facharzt für Allgemeinmedizin / Hausarzt im MVZ", "", "family medicine", "specialist"),
            ("Oberarzt (m/w/d) Orthopädie und Unfallchirurgie", "", "orthopedics & trauma", "attending"),
            ("Assistenzarzt (m/w/d) Kinder- und Jugendmedizin", "", "pediatrics", "resident"),
            ("Facharzt (m/w/d) für Augenheilkunde", "", "ophthalmology", "specialist"),
            ("Oberarzt Gynäkologie und Geburtshilfe", "", "ob / gyn", "attending"),
            ("Facharzt für Dermatologie und Venerologie", "", "dermatology", "specialist"),
            ("Facharzt (m/w/d) Neurologie", "", "neurology", "specialist"),
            ("Oberarzt Urologie (m/w/d)", "", "urology & ent", "attending"),
            ("Facharzt für Pathologie", "", "pathology & lab", "specialist"),
            ("Betriebsarzt / Facharzt für Arbeitsmedizin", "", "occupational & rehab", "specialist"),
            ("Assistenzarzt (m/w/d)", "Assistenzarzt/-ärztin", "general / unspecified", "resident"),
        ]
        for title, occ, exp_spec, exp_lvl in cases:
            with self.subTest(title=title):
                spec, reason = classify_posting(title, occupation=occ)
                self.assertEqual(reason, "", f"Unexpectedly excluded: {title} ({reason})")
                self.assertEqual(spec, exp_spec)
                self.assertEqual(classify_career_level(title, occupation=occ), exp_lvl)

    def test_french_swiss_romandie_physicians(self):
        cases = [
            ("Médecin interne en radiologie - 100%", "radiology & nuclear", "resident"),
            ("Médecin chef·fe de clinique en soins palliatifs à 80-100%", "anesthesia & icu", "attending"),
            ("Médecin adjoint ou adjointe responsable de l'unité de radiologie ORL", "radiology & nuclear", "attending"),
            ("Médecin assistant en pédiatrie", "pediatrics", "resident"),
            ("Médecin urgentiste entre 50% et 100%", "anesthesia & icu", "specialist"),
            ("Médecin-chef de service de psychiatrie", "psychiatry", "chief"),
            ("Un.e médecin agréé.e interniste bariatrique à 100 %", "internal medicine", "specialist"),
            ("Médecin assistant en chirurgie viscérale", "general & visceral surgery", "resident"),
            ("Médecin spécialiste en gynécologie et obstétrique", "ob / gyn", "specialist"),
        ]
        for title, exp_spec, exp_lvl in cases:
            with self.subTest(title=title):
                spec, reason = classify_posting(title)
                self.assertEqual(reason, "", f"Unexpectedly excluded: {title} ({reason})")
                self.assertEqual(spec, exp_spec)
                self.assertEqual(classify_career_level(title), exp_lvl)

    def test_italian_swiss_physicians(self):
        cases = [
            ("Medico assistente in Angiologia (80-100%)", "internal medicine", "resident"),
            ("Medico capoclinica in medicina interna", "internal medicine", "attending"),
            ("Medico primario di chirurgia", "general & visceral surgery", "chief"),
        ]
        for title, exp_spec, exp_lvl in cases:
            with self.subTest(title=title):
                spec, reason = classify_posting(title)
                self.assertEqual(reason, "")
                self.assertEqual(spec, exp_spec)
                self.assertEqual(classify_career_level(title), exp_lvl)

    def test_exclusions_dental_vet_non_physician(self):
        excluded_cases = [
            ("Zahnarzt / Zahnärztin (m/w/d)", "dental (excluded)"),
            ("Médecin-dentiste à 80%", "dental (excluded)"),
            ("Kieferorthopäde (m/w/d)", "dental (excluded)"),
            ("Tierarzt / Tierärztin Kleintierpraxis", "veterinary (excluded)"),
            ("Pflegefachkraft Intensivmedizin (m/w/d)", "non-physician role"),
            ("Infirmier/-ère anesthésiste (CDD à 100%)", "non-physician role"),
            ("Medizinische Fachangestellte (MFA) Kardiologie", "non-physician role"),
            ("Medizinische/r Praxisassistent:in MPA 100%", "non-physician role"),
            ("Secrétaire médical-e 60%", "non-physician role"),
            ("Technicien(ne) en radiologie médicale", "non-physician role"),
            ("Physiotherapeut (m/w/d) Orthopädie", "non-physician role"),
            ("Psychologe / Psychologin (m/w/d)", "non-physician role"),
            ("Initiativbewerbung Assistenzarzt", "invalid"),
            ("Zivildienstleistender Assistenzarzt", "invalid"),
            ("Médecin au recrutement à Aarau", "invalid"),
            ("Apprentissage de Cuisinier·ère CFC", "invalid"),
            ("Software Engineer Healthcare", "not a physician title"),
        ]
        for title, exp_reason in excluded_cases:
            with self.subTest(title=title):
                _, reason = classify_posting(title)
                self.assertEqual(reason, exp_reason)

    def test_employer_types(self):
        self.assertEqual(classify_employer_type("Hôpitaux universitaires de Genève (HUG)"), ("university_hospital", False))
        self.assertEqual(classify_employer_type("Charité - Universitätsmedizin Berlin"), ("university_hospital", False))
        self.assertEqual(classify_employer_type("Helios Klinikum München"), ("hospital", False))
        self.assertEqual(classify_employer_type("MVZ Kardiologie Zentrum"), ("outpatient_mvz", False))
        self.assertEqual(classify_employer_type("Doctari GmbH Ärztevermittlung"), ("agency", True))
        self.assertEqual(classify_employer_type("Deutsche Rentenversicherung Reha-Zentrum"), ("rehab", False))

    def test_language_detection(self):
        self.assertEqual(detect_language("Assistenzarzt Innere Medizin", "Wir suchen für unsere Klinik"), "de")
        self.assertEqual(detect_language("Médecin interne en radiologie", "Rejoignez notre équipe au sein de notre hôpital"), "fr")
        self.assertEqual(detect_language("Medico assistente in Angiologia", "Ricerchiamo per il nostro ospedale"), "it")


if __name__ == "__main__":
    unittest.main()
