"""Unit tests for clinical & work-benefit signal matcher."""

import unittest
from src.matcher import extract_signals


class TestMatcher(unittest.TestCase):
    def test_text_and_flag_matching(self):
        signals = dict(
            extract_signals(
                "Assistenzarzt (m/w/d) Innere Medizin 80-100% - volle Weiterbildungsermächtigung",
                "Unbefristet, Tarifvertrag TV-Ärzte VKA, Sonographie, Endoskopie, Notfallmedizin, Kita vorhanden.",
                structured_flags={"telemedicine_remote": True},
            )
        )
        for expected in [
            "part_time",
            "permanent",
            "tarifvertrag",
            "ultrasound",
            "endoscopy",
            "emergency_medicine",
            "childcare",
            "full_residency_accreditation",
            "telemedicine_remote",
        ]:
            self.assertIn(expected, signals)

    def test_french_signals(self):
        signals = dict(
            extract_signals(
                "Médecin chef de clinique en soins intensifs 80%",
                "CDI, titre de spécialiste FMH souhaité, formation continue, crèche sur site.",
            )
        )
        for expected in ["part_time", "permanent", "intensive_care", "approbation_fmh", "training_budget", "childcare"]:
            self.assertIn(expected, signals)


if __name__ == "__main__":
    unittest.main()
