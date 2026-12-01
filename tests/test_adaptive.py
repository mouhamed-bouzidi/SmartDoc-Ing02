import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from adaptive import rank_result


class AdaptiveRankingTests(unittest.TestCase):
    def test_complete_fields_rank_higher_than_missing_fields_at_same_confidence(self):
        full = {"nom_entreprise": "Demo", "matricule_fiscal": "1234567M", "adresse": "Rue X"}
        partial = {"nom_entreprise": "Demo", "matricule_fiscal": None, "adresse": None}
        self.assertGreater(rank_result(full, 80), rank_result(partial, 80))

    def test_higher_ocr_confidence_ranks_higher_for_same_fields(self):
        fields = {"nom_entreprise": "Demo", "matricule_fiscal": "1234567M", "adresse": "Rue X"}
        self.assertGreater(rank_result(fields, 90), rank_result(fields, 60))


if __name__ == "__main__":
    unittest.main()
