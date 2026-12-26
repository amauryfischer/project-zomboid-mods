import argparse
import copy
import glob
import os
import xml.etree.ElementTree as ET

KC_PREFIX = "KC_"
MELEE_DELAY_FACTOR = 0.25
IDLE_BLEND = "0.25"
IDLE_SPEED = "2.0"
# Impact du clip fabriqué par `remix_anims.py revers` (REVERS_PATH)
REVERS_IMPACT = "0.32"
REVERS_CLIPS = {
    "1handed/1HDefault.xml": "KC_Attack1Hand01_Revers",
    "2handed/2HDefault.xml": "KC_AttackBat01_Revers",
}
# Les mods « Slower » écrasent ces fichiers par une version d'avant la refonte des demi-tours :
# structure du jeu actuel, à l'allure qu'ils imposent.
MOVEMENT_SPEEDS = {
    "run/defaultRun.xml": "0.90",
    "sprint/defaultSprint.xml": "0.86",
    "movement/defaultWalk.xml": "0.94",
}


def _keys(elements):
    counts = {}
    keys = []
    for el in elements:
        index = counts.get(el.tag, 0)
        counts[el.tag] = index + 1
        keys.append((el.tag, el.get("x_name", ""), index))
    return keys


def _merge(child, parent):
    # Même algorithme que PZXmlUtil.resolve : x_name sinon rang parmi les balises identiques
    if len(child) == 0:
        return copy.deepcopy(child)
    result = ET.Element(child.tag, {**parent.attrib, **child.attrib})
    merged = [copy.deepcopy(el) for el in parent]
    parent_keys = _keys(list(parent))
    for (tag, name, index), el in zip(_keys(list(child)), child):
        match = None
        for i, (ptag, pname, pindex) in enumerate(parent_keys):
            if ptag == tag and ((name and pname == name) or (not name and pindex == index)):
                match = i
                break
        if match is None:
            merged.append(copy.deepcopy(el))
            parent_keys.append((tag, name, index))
        else:
            merged[match] = _merge(el, merged[match])
    result.extend(merged)
    return result


def resolve(path):
    root = ET.parse(path).getroot()
    parent_file = root.get("x_extends")
    if not parent_file:
        return root
    merged = _merge(root, resolve(os.path.join(os.path.dirname(path), parent_file)))
    merged.attrib.pop("x_extends", None)
    return merged


def _text(el, tag, default=""):
    value = el.findtext(tag)
    return default if value is None else value.strip()


def rank(node):
    return (int(_text(node, "m_ConditionPriority", "0") or 0), len(node.findall("m_Conditions")))


def passes(node, variables):
    for cond in node.findall("m_Conditions"):
        kind = _text(cond, "m_Type", "STRING")
        expected = _text(cond, "m_Value") or _text(cond, "m_StringValue")
        actual = variables.get(_text(cond, "m_Name").lower())
        if kind == "BOOL":
            if (actual is True) != (expected.lower() == "true"):
                return False
        elif kind in ("STRING", "STRNEQ"):
            same = expected.lower() == ("" if actual is None else str(actual).lower())
            if same != (kind == "STRING"):
                return False
        else:
            raise ValueError("type de condition non géré : " + kind)
    return True


def select(nodes, variables):
    # Réplique AnimState.getAnimNodes : tous les éligibles du meilleur rang jouent ensemble
    variables = {k.lower(): v for k, v in variables.items()}
    chosen = []
    best = None
    for node in sorted(nodes, key=rank, reverse=True):
        if best is not None and rank(best) > rank(node):
            break
        if passes(node, variables):
            best = node
            chosen.append(node)
    return chosen


def _sub(tag, text):
    el = ET.Element(tag)
    el.text = text
    return el


def _insert_after_last(node, tag, new):
    children = list(node)
    last = max((i for i, el in enumerate(children) if el.tag == tag), default=len(children) - 1)
    node.insert(last + 1, new)


def _impact_pc(node):
    for event in node.findall("m_Events"):
        if _text(event, "m_EventName") == "AttackCollisionCheck" and event.find("m_TimePc") is not None:
            return _text(event, "m_TimePc")
    return None


def transform(node, on_floor):
    kc = copy.deepcopy(node)
    kc.insert(1, _sub("m_ConditionPriority", "1"))
    condition = ET.Element("m_Conditions")
    condition.extend([_sub("m_Name", "KCActive"), _sub("m_Type", "STRING"), _sub("m_Value", "on")])
    _insert_after_last(kc, "m_Conditions", condition)
    marker = ET.Element("m_Events")
    marker.extend([_sub("m_EventName", "SetVariable"), _sub("m_Time", "Start"), _sub("m_ParameterValue", "KCNode=kc")])
    _insert_after_last(kc, "m_Events", marker)
    if on_floor:
        return kc
    speed = kc.find("m_SpeedScale")
    if speed is not None and speed.text and speed.text.strip() == "CombatSpeed":
        speed.text = "KCSpeed"
    for transition in kc.findall("m_Transitions"):
        for tag, value in (("m_blendInTime", IDLE_BLEND), ("m_blendOutTime", IDLE_BLEND), ("m_speedScale", IDLE_SPEED)):
            if transition.find(tag) is not None:
                transition.find(tag).text = value
    impact = _impact_pc(kc)
    for event in kc.findall("m_Events"):
        name = _text(event, "m_EventName")
        if name == "SetMeleeDelay":
            param = event.find("m_ParameterValue")
            param.text = "%g" % (float(param.text) * MELEE_DELAY_FACTOR)
        elif name == "BlockMovement" and impact and _text(event, "m_ParameterValue") == "FALSE" and _text(event, "m_Time") == "End":
            # m_Time l'emporte sur m_TimePc dans AnimEvent : l'héritage peut laisser les deux
            for tag in ("m_Time", "m_TimePc"):
                for old in event.findall(tag):
                    event.remove(old)
            event.insert(1, _sub("m_TimePc", impact))
    return kc


def vanilla_files(melee_dir):
    return sorted(glob.glob(os.path.join(melee_dir, "*.xml")) + glob.glob(os.path.join(melee_dir, "*", "*.xml")))


def generate(melee_dir, out_dir):
    for old in glob.glob(os.path.join(out_dir, "**", KC_PREFIX + "*.xml"), recursive=True):
        os.remove(old)
    written = []
    for path in vanilla_files(melee_dir):
        rel = os.path.relpath(path, melee_dir)
        target = os.path.join(out_dir, os.path.dirname(rel), KC_PREFIX + os.path.basename(rel))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        kc = transform(resolve(path), "OnFloor" in os.path.basename(path))
        ET.indent(kc, "\t")
        ET.ElementTree(kc).write(target, encoding="utf-8", xml_declaration=True)
        written.append(target)
    return written


def reverse_node(node, clip):
    kc = transform(node, False)
    kc.find("m_ConditionPriority").text = "2"
    for anim in [kc.find("m_AnimName")] + kc.findall("m_2DBlends/m_AnimName"):
        anim.text = clip
    for name, kind, value in (("KCRevers", "STRING", "on"), ("CriticalHit", "BOOL", "false"), ("attackType", "STRNEQ", "miss")):
        condition = ET.Element("m_Conditions")
        condition.extend([_sub("m_Name", name), _sub("m_Type", kind), _sub("m_Value", value)])
        _insert_after_last(kc, "m_Conditions", condition)
    impact = _impact_pc(node)
    for event in kc.findall("m_Events"):
        if _text(event, "m_TimePc") == impact:
            event.find("m_TimePc").text = REVERS_IMPACT
        param = event.find("m_ParameterValue")
        if param is not None and param.text == "ZombieHitReaction=HeadLeft":
            param.text = "ZombieHitReaction=HeadRight"
        elif param is not None and param.text == "KCNode=kc":
            param.text = "KCNode=revers"
    return kc


def generate_revers(melee_dir, out_dir):
    for rel, clip in REVERS_CLIPS.items():
        kc = reverse_node(resolve(os.path.join(melee_dir, rel)), clip)
        ET.indent(kc, "\t")
        path = os.path.join(out_dir, os.path.dirname(rel), KC_PREFIX + "Revers_" + os.path.basename(rel))
        ET.ElementTree(kc).write(path, encoding="utf-8", xml_declaration=True)


def generate_movement(player_dir, out_dir):
    for rel, speed in MOVEMENT_SPEEDS.items():
        node = resolve(os.path.join(player_dir, rel))
        node.find("m_SpeedScale").text = speed
        target = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        ET.indent(node, "\t")
        ET.ElementTree(node).write(target, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description="Génère les nœuds de combat et de déplacement de KnoxCombat")
    parser.add_argument("player_dir", help="media/AnimSets/player de l'installation vanilla")
    parser.add_argument("out_dir", help="media/AnimSets/player du mod")
    args = parser.parse_args()
    written = generate(os.path.join(args.player_dir, "melee"), os.path.join(args.out_dir, "melee"))
    generate_revers(os.path.join(args.player_dir, "melee"), os.path.join(args.out_dir, "melee"))
    generate_movement(args.player_dir, args.out_dir)
    print("%d nœuds écrits" % (len(written) + len(REVERS_CLIPS) + len(MOVEMENT_SPEEDS)))


if __name__ == "__main__":
    main()
