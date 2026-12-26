import copy
import itertools
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import gen_animsets as ga

MELEE = "/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/AnimSets/player/melee"


def node(rel):
    return ga.resolve(os.path.join(MELEE, rel))


def texts(el, path):
    return [e.text.strip() for e in el.findall(path)]


def events(el, name):
    return [e for e in el.findall("m_Events") if e.findtext("m_EventName").strip() == name]


def canonical(el):
    el = copy.deepcopy(el)
    for sub in el.iter():
        sub.text = (sub.text or "").strip()
        sub.tail = ""
    return ET.tostring(el, encoding="unicode")


def normalize_generated(kc):
    kc = copy.deepcopy(kc)
    kc.remove(kc.find("m_ConditionPriority"))
    for cond in kc.findall("m_Conditions"):
        if cond.findtext("m_Name") == "KCActive":
            kc.remove(cond)
    for event in events(kc, "SetVariable"):
        if event.findtext("m_ParameterValue") == "KCNode=kc":
            kc.remove(event)
    return kc


def blank_tuned_fields(el):
    el = copy.deepcopy(el)
    speed = el.find("m_SpeedScale")
    if speed is not None and speed.text.strip() in ("CombatSpeed", "KCSpeed"):
        speed.text = "X"
    for transition in el.findall("m_Transitions"):
        for tag in ("m_blendInTime", "m_blendOutTime", "m_speedScale"):
            if transition.find(tag) is not None:
                transition.find(tag).text = "X"
    for event in events(el, "SetMeleeDelay"):
        event.find("m_ParameterValue").text = "X"
    for event in events(el, "BlockMovement"):
        if event.findtext("m_ParameterValue").strip() == "FALSE":
            for tag in ("m_Time", "m_TimePc"):
                for old in event.findall(tag):
                    event.remove(old)
            event.insert(1, ET.Element("m_Time"))
    return el


def lifestyle_copy(vanilla):
    ls = copy.deepcopy(vanilla)
    cond = ET.SubElement(ls, "m_Conditions")
    for tag, value in (("m_Name", "LSCombatSpeed"), ("m_Type", "STRING"), ("m_StringValue", "Execute")):
        ET.SubElement(cond, tag).text = value
    return ls


VARIABLE_GRID = {
    "Weapon": ["", "1handed", "2handed", "knife", "spear", "heavy", "chainsaw"],
    "attackType": ["", "miss", "overhead", "uppercut"],
    "AttackType": ["", "charge", "default", "miss"],
    "CriticalHit": [False, True],
    "AimFloorAnim": [False, True],
    "AttackFromBehind": [False, True],
}


def grid():
    names = list(VARIABLE_GRID)
    for values in itertools.product(*(VARIABLE_GRID[n] for n in names)):
        yield dict(zip(names, values))


class ResolveTest(unittest.TestCase):
    def test_heritage_2hoverhead(self):
        n = node("2handed/2HOverhead.xml")
        self.assertIsNone(n.get("x_extends"))
        self.assertEqual(texts(n, "m_Conditions/m_Name"), ["Weapon", "AimFloorAnim", "attackType"])
        self.assertEqual(texts(n, "m_2DBlends/m_AnimName"), ["Bob_AttackBat02_Hit"] * 4)
        self.assertEqual(texts(n, "m_2DBlends/m_XPos"), ["0.00", "-1.00", "1.00", "0.00"])
        reactions = [e.findtext("m_ParameterValue") for e in events(n, "SetVariable")]
        self.assertIn("ZombieHitReaction=HeadTop", reactions)
        self.assertEqual(len(events(n, "AttackCollisionCheck")), 1)

    def test_heritage_sur_deux_niveaux(self):
        n = node("2handed/2HOverheadCrit.xml")
        self.assertEqual(len(n.findall("m_Conditions")), 4)

    def test_choix_vanilla(self):
        nodes = [node(os.path.relpath(p, MELEE)) for p in ga.vanilla_files(MELEE)]
        base = {"Weapon": "2handed", "AimFloorAnim": False, "CriticalHit": False, "attackType": ""}
        cases = [({}, ["2HDefault"]), ({"attackType": "overhead"}, ["2HOverhead"]),
                 ({"attackType": "overhead", "CriticalHit": True}, ["2HOverheadCrit"]),
                 ({"AimFloorAnim": True}, ["2HOnFloor"]), ({"attackType": "miss"}, ["2HMiss"])]
        for extra, expected in cases:
            chosen = ga.select(nodes, {**base, **extra})
            self.assertEqual([n.findtext("m_Name") for n in chosen], expected, extra)


class TransformTest(unittest.TestCase):
    def test_2hdefault_regle(self):
        kc = ga.transform(node("2handed/2HDefault.xml"), on_floor=False)
        self.assertEqual(kc.findtext("m_Name"), "2HDefault")
        self.assertEqual(kc.findtext("m_ConditionPriority"), "1")
        self.assertEqual(kc.findtext("m_SpeedScale"), "KCSpeed")
        self.assertEqual(texts(kc, "m_Transitions/m_blendInTime"), ["0.25"] * 3)
        self.assertEqual(texts(kc, "m_Transitions/m_speedScale"), ["2.0"] * 3)
        self.assertEqual([e.findtext("m_ParameterValue") for e in events(kc, "SetMeleeDelay")], ["3"])
        unblock = [e for e in events(kc, "BlockMovement") if e.findtext("m_ParameterValue") == "FALSE"]
        self.assertEqual([e.findtext("m_TimePc") for e in unblock], ["0.25"])

    def test_couteau_delai_et_impact_propres(self):
        kc = ga.transform(node("1handed/KnifeDefault.xml"), on_floor=False)
        self.assertEqual([e.findtext("m_ParameterValue") for e in events(kc, "SetMeleeDelay")], ["2"])

    def test_attaque_au_sol_garde_son_timing(self):
        vanilla = node("2handed/2HOnFloor.xml")
        kc = ga.transform(vanilla, on_floor=True)
        self.assertEqual(canonical(normalize_generated(kc)), canonical(vanilla))


class GenerateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.written = ga.generate(MELEE, cls.tmp.name)
        cls.vanilla = {os.path.relpath(p, MELEE): ga.resolve(p) for p in ga.vanilla_files(MELEE)}
        cls.generated = {}
        for path in cls.written:
            rel = os.path.relpath(path, cls.tmp.name)
            cls.generated[os.path.join(os.path.dirname(rel), os.path.basename(rel)[len(ga.KC_PREFIX):])] = ET.parse(path).getroot()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_une_copie_par_noeud_vanilla(self):
        self.assertEqual(len(self.vanilla), 40)
        self.assertEqual(sorted(self.generated), sorted(self.vanilla))

    def test_seules_differences_attendues(self):
        for rel, vanilla in self.vanilla.items():
            kc = self.generated[rel]
            self.assertEqual(canonical(blank_tuned_fields(normalize_generated(kc))), canonical(blank_tuned_fields(vanilla)), rel)

    def test_regeneration_remplace_les_anciennes_copies(self):
        again = ga.generate(MELEE, self.tmp.name)
        self.assertEqual(len(again), 40)

    def test_copie_kc_seule_quand_active(self):
        vanilla = list(self.vanilla.values())
        kc = [self.generated[k] for k in self.vanilla]
        lifestyle = [lifestyle_copy(n) for n in vanilla]
        by_id = {id(k): v for k, v in zip(kc, vanilla)}
        for variables in grid():
            expected = ga.select(vanilla, variables)
            for ls in ("End", "Execute"):
                chosen = ga.select(vanilla + kc + lifestyle, {**variables, "KCActive": "on", "LSCombatSpeed": ls})
                self.assertTrue(all(id(n) in by_id for n in chosen), variables)
                self.assertEqual([by_id[id(n)] for n in chosen], expected, (variables, ls))
            off = ga.select(vanilla + kc, {**variables, "KCActive": ""})
            self.assertEqual(off, expected, variables)


class ReversTest(unittest.TestCase):
    def test_revers_seul_choisi_sauf_critique_vide_et_sol(self):
        with tempfile.TemporaryDirectory() as out:
            nodes = [ET.parse(p).getroot() for p in ga.generate(MELEE, out)]
            ga.generate_revers(MELEE, out)
            for rel in ga.REVERS_CLIPS:
                path = os.path.join(out, os.path.dirname(rel), "KC_Revers_" + os.path.basename(rel))
                nodes.append(ET.parse(path).getroot())
        for variables in grid():
            chosen = ga.select(nodes, {**variables, "KCActive": "on", "KCRevers": "on"})
            played = any("Revers" in n.findtext("m_AnimName") for n in chosen)
            expected = (variables["Weapon"] in ("1handed", "2handed") and not variables["CriticalHit"]
                        and not variables["AimFloorAnim"] and {k.lower(): v for k, v in variables.items()}["attacktype"] != "miss")
            self.assertEqual(played, expected, variables)
            if played:
                self.assertEqual(len(chosen), 1, variables)
                self.assertIn("ZombieHitReaction=HeadRight", [e.findtext("m_ParameterValue") for e in events(chosen[0], "SetVariable")])
                self.assertEqual([e.findtext("m_TimePc") for e in events(chosen[0], "AttackCollisionCheck")], ["0.32"])
            off = ga.select(nodes, {**variables, "KCActive": "on", "KCRevers": "off"})
            self.assertFalse(any("Revers" in n.findtext("m_AnimName") for n in off))


class MovementTest(unittest.TestCase):
    def test_seule_la_vitesse_change(self):
        player = os.path.dirname(MELEE)
        with tempfile.TemporaryDirectory() as out:
            ga.generate_movement(player, out)
            for rel, speed in ga.MOVEMENT_SPEEDS.items():
                made, vanilla = ga.resolve(os.path.join(out, rel)), ga.resolve(os.path.join(player, rel))
                self.assertEqual(made.findtext("m_SpeedScale"), speed)
                made.find("m_SpeedScale").text = vanilla.findtext("m_SpeedScale")
                flat = lambda n: [(e.tag, e.get("x_name"), (e.text or "").strip()) for e in n.iter()]
                self.assertEqual(flat(made), flat(vanilla))


if __name__ == "__main__":
    unittest.main()
