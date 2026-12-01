import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extract import fix_roman, find_field, match_label, parse_matricule


def row(label, value, has_label=True, cy=0.0):
    words = [{"t": t, "x0": 0, "y0": 0, "x1": 1, "y1": 1, "cx": 0, "cy": cy, "h": 10} for t in value.split()]
    return {"label_text": label, "label": match_label(label, "fr") if label else None,
            "value_words": words, "cy": cy, "has_label_words": has_label}


class MatriculeTests(unittest.TestCase):
    def test_simple_format(self):
        self.assertEqual(parse_matricule("1584392M"), "1584392M")

    def test_spaces_and_label_noise(self):
        self.assertEqual(parse_matricule("N° fiscal : 1584392 M"), "1584392M")

    def test_arabic_indic_digits(self):
        self.assertEqual(parse_matricule("١٦٢٩٤٨٥A"), "1629485A")

    def test_long_format(self):
        self.assertEqual(parse_matricule("1234567/A/M/000"), "1234567/A/M/000")

    def test_no_match(self):
        self.assertIsNone(parse_matricule("B04289152018"))
        self.assertIsNone(parse_matricule(None))


class LabelTests(unittest.TestCase):
    def test_target_labels(self):
        self.assertEqual(match_label("Raison sociale", "fr")[0], "nom_entreprise")
        self.assertEqual(match_label("N° d'immatriculation fiscale", "fr")[0], "matricule_fiscal")
        self.assertEqual(match_label("Adresse", "fr")[0], "adresse")

    def test_commercial_name_is_not_company_name(self):
        self.assertEqual(match_label("Nom commercial", "fr")[0], "_autres")

    def test_arabic_label_with_one_damaged_word(self):
        self.assertEqual(match_label("رقم المعرف Lal", "ar")[0], "matricule_fiscal")

    def test_unknown_label(self):
        self.assertIsNone(match_label("xyz", "fr"))


class FieldTests(unittest.TestCase):
    def test_multiline_value_stops_at_next_label(self):
        table = [
            row("Adresse", "18, rue des Oliviers,", cy=100),
            row("", "Zone Industrielle 2035 Ariana", has_label=False, cy=130),
            row("Capital en Dinar Tunisien", "420 000,000", cy=160),
        ]
        text, _ = find_field(table, "adresse")
        self.assertEqual(text, "18, rue des Oliviers, Zone Industrielle 2035 Ariana")


class RomanNumeralTests(unittest.TestCase):
    def test_fix(self):
        self.assertEqual(fix_roman("Zone Charguia Il, 2035"), "Zone Charguia II, 2035")
        self.assertEqual(fix_roman("rue des Oliviers"), "rue des Oliviers")


if __name__ == "__main__":
    unittest.main()
