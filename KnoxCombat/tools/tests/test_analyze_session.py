import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import analyze_session as an

JOURNAL = """
LOG  : Lua          f:1> :\t[KnoxCombat] \t[KnoxCombat] mesure t=1 arme=Base.BaseballBat weapon=2handed kc=on dur=480 node=kc speed=1.6 combat=1.1 type=default crit=false touche=true ls=End
LOG  : Lua          f:2> :\t[KnoxCombat] \t[KnoxCombat] mesure t=2 arme=Base.BaseballBat weapon=2handed kc=on dur=500 node=kc speed=1.6 combat=1.1 type=overhead crit=true touche=false ls=Execute
LOG  : Lua          f:3> :\t[KnoxCombat] \t[KnoxCombat] mesure t=3 arme=mains-nues weapon= kc=off dur=700 node= speed=0 combat=1.1 type=miss crit=false touche=false ls=End
LOG  : General      f:4> bruit sans rapport
"""


class AnalyzeSessionTest(unittest.TestCase):
    def test_lit_les_lignes_de_mesure(self):
        rows = an.parse(JOURNAL)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["arme"], "Base.BaseballBat")
        self.assertEqual(rows[0]["dur"], 480)
        self.assertTrue(rows[0]["touche"])
        self.assertTrue(rows[1]["crit"])

    def test_regroupe_par_arme_et_etat(self):
        summary = an.summarize(an.parse(JOURNAL))
        two_handed = [row for row in summary if row["weapon"] == "2handed"][0]
        self.assertEqual((two_handed["n"], two_handed["median"], two_handed["node_kc"]), (2, 490, 2))
        self.assertEqual((two_handed["touche"], two_handed["crit"], two_handed["ls_autre"]), (1, 1, 1))
        bare = [row for row in summary if row["weapon"] == "mains-nues"][0]
        self.assertEqual((bare["kc"], bare["n"], bare["node_kc"]), ("off", 1, 0))

    def test_compare_la_mediane_au_vanilla_connu(self):
        report = an.report(an.summarize(an.parse(JOURNAL)))
        self.assertIn("-24%", report)

    def test_journal_sans_mesure(self):
        self.assertEqual(an.parse("rien ici"), [])


if __name__ == "__main__":
    unittest.main()
