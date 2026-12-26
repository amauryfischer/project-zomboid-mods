import os
import re
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import remix_anims as ra

BOB = "/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/anims_X/Bob"


def load(name):
    with open(os.path.join(BOB, name), encoding="latin-1", newline="") as f:
        return f.read()


def keys_of(xf, bone, ktype):
    return [lines for _, t, lines in dict(xf.tracks)[bone] if t == ktype][0]


def forward_kinematics(xf, tracks):
    local = {}
    for bone, keys in tracks:
        by_type = {t: lines for _, t, lines in keys}
        rot = by_type[ra.KEY_ROT][0][1]
        pos = by_type[ra.KEY_POS][0][1]
        m = np.eye(4)
        m[:3, :3] = ra.quat_to_mat(rot)
        m[3, :3] = pos
        local[bone] = m
    world = {}

    def get(bone):
        if bone not in world:
            parent = xf.frames[bone][0]
            world[bone] = local[bone] if parent is None else local[bone] @ get(parent)
        return world[bone]

    for bone in local:
        get(bone)
    return world


@unittest.skipUnless(os.path.isdir(BOB), "installation Project Zomboid absente")
class RemixAnimsTest(unittest.TestCase):
    def test_relecture_identique(self):
        for name in ("Bob_Attack1Hand01_Hit.X", "Bob_AttackBat01_Hit.X"):
            text = load(name)
            self.assertEqual(ra.write(ra.parse(text)), text, name)

    def test_convention_quaternion_du_fichier(self):
        xf = ra.parse(load("Bob_Attack1Hand01_Hit.X"))
        quat = keys_of(xf, "Dummy01", ra.KEY_ROT)[0][1]
        np.testing.assert_allclose(ra.quat_to_mat(quat), xf.frames["Dummy01"][1][:3, :3], atol=1e-5)

    def test_quaternion_aller_retour(self):
        for q in ([1, 0, 0, 0], [-0.301120, 0.405544, 0.582969, 0.636402], [0, 0, 1, 0], [0.5, -0.5, 0.5, 0.5]):
            m = ra.quat_to_mat(q)
            np.testing.assert_allclose(ra.quat_to_mat(ra.mat_to_quat(m)), m, atol=1e-5)

    def test_squelette_symetrique(self):
        ra.reflections(ra.parse(load("Bob_Attack1Hand01_Hit.X")))

    def test_fichier_sans_skinweights_leve_une_erreur(self):
        text = re.sub(r"SkinWeights \{.*?\}", "", load("Bob_Attack1Hand01_Hit.X"), flags=re.S)
        with self.assertRaises(ValueError):
            ra.reflections(ra.parse(text))

    def test_fichier_sans_animationset_leve_une_erreur(self):
        with self.assertRaises(ValueError):
            ra.parse("xof 0303txt 0032\r\n")

    def test_double_miroir_redonne_l_original(self):
        xf = ra.parse(load("Bob_Attack1Hand01_Hit.X"))
        back = ra.mirror(ra.mirror(xf, "tmp"), xf.set_name)
        for (bone, keys), (_, keys_back) in zip(xf.tracks, back.tracks):
            for (_, ktype, lines), (_, _, lines_back) in zip(keys, keys_back):
                for (tick, vals), (tick_back, vals_back) in zip(lines, lines_back):
                    self.assertEqual(tick, tick_back)
                    if ktype == ra.KEY_ROT:
                        self.assertAlmostEqual(abs(float(np.dot(vals, vals_back))), 1.0, places=4, msg=bone)
                    else:
                        np.testing.assert_allclose(vals_back, vals, atol=1e-5, err_msg=bone)

    def test_miroir_echange_gauche_et_droite(self):
        xf = ra.parse(load("Bob_Attack1Hand01_Hit.X"))
        mirrored = ra.mirror(xf, "KC_Test")
        ticks = lambda x, bone: [[t for t, _ in lines] for _, _, lines in dict(x.tracks)[bone]]
        self.assertEqual(ticks(mirrored, "Bip01_L_Hand"), ticks(xf, "Bip01_R_Hand"))
        self.assertEqual(ra.write(mirrored).count("AnimationSet KC_Test {"), 1)
        self.assertEqual(ra.mirror_name("Bip01_L_Finger0Nub"), "Bip01_R_Finger0Nub")
        self.assertEqual(ra.mirror_name("Bip01_Prop2"), "Bip01_Prop1")
        self.assertEqual(ra.mirror_name("Bip01_Spine1"), "Bip01_Spine1")

    def test_liaison_identique_entre_clips(self):
        xf1 = ra.parse(load("Bob_Attack1Hand01_Hit.X"))
        xf2 = ra.parse(load("Bob_AttackBat01_Hit.X"))
        self.assertEqual(set(xf1.bind), set(xf2.bind))
        self.assertEqual(len(xf1.bind), 28)
        for bone in xf1.bind:
            np.testing.assert_allclose(xf1.bind[bone], xf2.bind[bone], atol=1e-5, err_msg=bone)

    def test_miroir_reflete_les_positions_monde(self):
        xf = ra.parse(load("Bob_Attack1Hand01_Hit.X"))
        mirrored = ra.mirror(xf, "KC_Test")
        world = forward_kinematics(xf, xf.tracks)
        world_mirrored = forward_kinematics(mirrored, mirrored.tracks)
        _, s = ra.reflections(xf)
        axis = int(np.where(np.diag(s) < 0)[0][0])
        for bone in xf.bind:
            expected = world[ra.mirror_name(bone)][3, :3].copy()
            expected[axis] *= -1
            np.testing.assert_allclose(world_mirrored[bone][3, :3], expected, atol=5e-3, err_msg=bone)


class ReversTest(unittest.TestCase):
    def test_part_et_finit_au_repos_et_relit_a_l_identique(self):
        for name in ("Bob_Attack1Hand01_Hit.x", "Bob_AttackBat01_Hit.x"):
            source = ra.parse(load(name))
            made = ra.parse(ra.write(ra.revers(source, "KC_Test")))
            for bone, _ in source.tracks:
                before, after = keys_of(source, bone, ra.KEY_ROT), keys_of(made, bone, ra.KEY_ROT)
                self.assertEqual(before[-1][0], after[-1][0])
                for a, b in ((before[-1], after[0]), (before[0], after[-1])):
                    self.assertGreater(abs(np.dot(a[1], b[1])), 0.9999, bone)


if __name__ == "__main__":
    unittest.main()
