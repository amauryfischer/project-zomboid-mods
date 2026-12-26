import argparse
import re

import numpy as np

KEY_ROT, KEY_SCALE, KEY_POS = 0, 1, 2

SET_RE = re.compile(r"AnimationSet (\S+) \{")
ANIM_RE = re.compile(r" Animation \{\r\n  \r\n  \{ (\S+) \}\r\n(.*?)\r\n \}", re.S)
KEYBLOCK_RE = re.compile(r"  AnimationKey (\S+) \{\r\n   (\d+);\r\n   (\d+);\r\n(.*?)\r\n  \}", re.S)
KEYLINE_RE = re.compile(r"(\d+);(\d+);([^;]*);;")
FRAME_TOKEN_RE = re.compile(r"Frame (\S+) \{|\{|\}")
MATRIX_RE = re.compile(r"\s*FrameTransformMatrix \{\s*([^;]+);;")
SKIN_RE = re.compile(r'SkinWeights \{\s*"([^"]+)";\s*(\d+);(.*?)\}', re.S)
FLOAT_RE = re.compile(r"-?\d+\.\d+(?:[eE][-+]?\d+)?")


class XFile:
    def __init__(self, head, set_name, tracks, tail, frames, bind):
        self.head = head
        self.set_name = set_name
        self.tracks = tracks
        self.tail = tail
        self.frames = frames
        self.bind = bind


def _block_end(text, open_idx):
    depth = 0
    for i in range(open_idx, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i + 1
    raise ValueError("bloc AnimationSet non fermé")


def _parse_frames(head):
    frames, stack = {}, []
    for m in FRAME_TOKEN_RE.finditer(head):
        if m.group(1):
            enclosing = [s for s in stack if s]
            matrix = MATRIX_RE.match(head, m.end())
            local = np.eye(4)
            if matrix:
                local = np.array([float(v) for v in matrix.group(1).split(",")]).reshape(4, 4)
            frames[m.group(1)] = (enclosing[-1] if enclosing else None, local)
            stack.append(m.group(1))
        elif m.group(0) == "{":
            stack.append(None)
        elif stack:
            stack.pop()
    return frames


def _parse_bind(head):
    bind = {}
    for m in SKIN_RE.finditer(head):
        os = m.group(1)
        floats = FLOAT_RE.findall(m.group(3))
        if len(floats) != int(m.group(2)) + 16:
            raise ValueError(f"bloc SkinWeights inattendu pour {os}")
        offset = np.array([float(v) for v in floats[-16:]]).reshape(4, 4)
        bind[os] = np.linalg.inv(offset)
    return bind


def parse(text):
    m = SET_RE.search(text)
    if not m:
        raise ValueError("aucun AnimationSet dans le fichier")
    head = text[:m.start()]
    end = _block_end(text, m.end() - 1)
    body = text[m.end():end - 1]
    tracks = []
    for anim in ANIM_RE.finditer(body):
        keys = []
        for block in KEYBLOCK_RE.finditer(anim.group(2)):
            lines = [(int(t), [float(v) for v in vals.split(",")]) for t, _, vals in KEYLINE_RE.findall(block.group(4))]
            if len(lines) != int(block.group(3)):
                raise ValueError(f"nombre de clés inattendu pour {anim.group(1)}")
            keys.append((block.group(1), int(block.group(2)), lines))
        tracks.append((anim.group(1), keys))
    if body.count(" Animation {") != len(tracks):
        raise ValueError("bloc Animation au format inattendu")
    return XFile(head, m.group(1), tracks, text[end:], _parse_frames(head), _parse_bind(head))


def write(xf):
    anims = []
    for bone, keys in xf.tracks:
        blocks = []
        for name, ktype, lines in keys:
            rows = ["   %d;%d;%s;;" % (t, len(vals), ",".join("%.6f" % v for v in vals)) for t, vals in lines]
            blocks.append("  AnimationKey %s {\r\n   %d;\r\n   %d;\r\n%s;\r\n  }" % (name, ktype, len(lines), ",\r\n".join(rows)))
        anims.append(" Animation {\r\n  \r\n  { %s }\r\n\r\n%s\r\n }" % (bone, "\r\n\r\n".join(blocks)))
    return "%sAnimationSet %s {\r\n \r\n\r\n%s\r\n}%s" % (xf.head, xf.set_name, "\r\n\r\n".join(anims), xf.tail)


def quat_to_mat(q):
    w, x, y, z = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
        [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
        [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
    ])


def mat_to_quat(m):
    trace = np.trace(m)
    if trace > 0:
        s = 0.5 / np.sqrt(trace + 1.0)
        return [0.25 / s, (m[2, 1] - m[1, 2]) * s, (m[0, 2] - m[2, 0]) * s, (m[1, 0] - m[0, 1]) * s]
    i = int(np.argmax(np.diag(m)))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = np.sqrt(m[i, i] - m[j, j] - m[k, k] + 1.0) * 2
    q = [0.0, 0.0, 0.0, 0.0]
    q[i + 1] = 0.25 * s
    q[0] = (m[k, j] - m[j, k]) / s
    q[j + 1] = (m[j, i] + m[i, j]) / s
    q[k + 1] = (m[k, i] + m[i, k]) / s
    return q


def mirror_name(name):
    for a, b in (("_L_", "_R_"), ("Prop1", "Prop2")):
        if a in name:
            return name.replace(a, b)
        if b in name:
            return name.replace(b, a)
    return name


def reflections(xf, tol=1e-2):
    # les Frame d'un clip sont sa pose (donc asymétriques) ; la liaison SkinWeights est la référence stable.
    for bone, (parent, _) in xf.frames.items():
        twin = mirror_name(bone)
        if twin not in xf.frames:
            raise ValueError(f"os sans jumeau : {bone}")
        if parent is not None and xf.frames[twin][0] != mirror_name(parent):
            raise ValueError(f"hiérarchie asymétrique : {bone}")

    if not xf.bind:
        raise ValueError("aucun bloc SkinWeights : pose de liaison introuvable")

    gap = xf.bind["Bip01_L_Clavicle"][3, :3] - xf.bind["Bip01_R_Clavicle"][3, :3]
    s = np.eye(4)
    s[int(np.argmax(np.abs(gap))), int(np.argmax(np.abs(gap)))] = -1

    bind_q, worst = {}, []
    for bone in xf.bind:
        twin = mirror_name(bone)
        if twin not in xf.bind:
            raise ValueError(f"os lié sans jumeau lié : {bone}")
        q = xf.bind[bone] @ s @ np.linalg.inv(xf.bind[twin])
        rot = q[:3, :3]
        err = max(np.abs(rot.T @ rot - np.eye(3)).max(), abs(np.linalg.det(rot) + 1), np.abs(q[3, :3]).max())
        if err > tol:
            worst.append((err, bone))
        bind_q[bone] = q
    if worst:
        detail = ", ".join(f"{bone} ({err:.4f})" for err, bone in sorted(worst, reverse=True)[:5])
        raise ValueError(f"squelette de liaison non symétrique : {detail}")

    out = {}
    for bone in xf.frames:
        node = bone
        while node is not None and node not in bind_q:
            node = xf.frames[node][0]
        out[bone] = bind_q[node] if node is not None else s
    return out, s


def mirror(xf, set_name, tol=1e-2):
    refl, s = reflections(xf, tol)
    by_bone = dict(xf.tracks)
    tracks = []
    for bone, _ in xf.tracks:
        twin = mirror_name(bone)
        parent = xf.frames[bone][0]
        q = refl[bone][:3, :3]
        v = np.linalg.inv(refl[parent] if parent is not None else s)[:3, :3]
        keys = []
        for name, ktype, lines in by_bone[twin]:
            if ktype == KEY_ROT:
                new, prev = [], None
                for tick, quat in lines:
                    out = mat_to_quat(q @ quat_to_mat(quat) @ v)
                    # garde les quaternions voisins du même côté pour que l'interpolation ne fasse pas le grand tour
                    if prev is not None and np.dot(out, prev) < 0:
                        out = [-c for c in out]
                    new.append((tick, [float(c) for c in out]))
                    prev = out
            elif ktype == KEY_POS:
                new = [(tick, [float(c) for c in np.array(pos) @ v]) for tick, pos in lines]
            else:
                if any(abs(c - 1.0) > 1e-4 for _, scale in lines for c in scale):
                    raise ValueError(f"échelle non unitaire sur {twin}")
                new = [(tick, list(scale)) for tick, scale in lines]
            keys.append((name, ktype, new))
        tracks.append((bone, keys))
    return XFile(xf.head, set_name, tracks, xf.tail, xf.frames, xf.bind)


# (instant du revers, instant du clip source) : le retour au repos lu à l'envers arme à gauche,
# puis la frappe à l'envers balaie vers la droite, impact à 32 %.
REVERS_PATH = ((0.0, 1.0), (0.26, 0.42), (0.38, 0.12), (1.0, 0.0))


def _revers_source(t):
    for (t0, u0), (t1, u1) in zip(REVERS_PATH, REVERS_PATH[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            if t1 < 0.3:
                k = k * k
            elif t1 == 1.0:
                k = 1 - (1 - k) ** 2
            return u0 + (u1 - u0) * k
    return REVERS_PATH[-1][1]


def _sample(lines, tick, is_rot):
    for (t0, a), (t1, b) in zip(lines, lines[1:]):
        if tick <= t1:
            a, b = np.array(a), np.array(b)
            if is_rot and np.dot(a, b) < 0:
                b = -b
            v = a + (b - a) * ((tick - t0) / (t1 - t0))
            return v / np.linalg.norm(v) if is_rot else v
    return np.array(lines[-1][1])


def revers(xf, set_name, steps=60):
    end = max(lines[-1][0] for _, keys in xf.tracks for _, _, lines in keys)
    tracks = []
    for bone, keys in xf.tracks:
        new_keys = []
        for name, ktype, lines in keys:
            new, prev = [], None
            for i in range(steps + 1):
                v = _sample(lines, _revers_source(i / steps) * end, ktype == KEY_ROT)
                if ktype == KEY_ROT and prev is not None and np.dot(v, prev) < 0:
                    v = -v
                new.append((round(i * end / steps), [float(c) for c in v]))
                prev = v
            new_keys.append((name, ktype, new))
        tracks.append((bone, new_keys))
    return XFile(xf.head, set_name, tracks, xf.tail, xf.frames, xf.bind)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Remix de clips .X de Project Zomboid")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for cmd, aide in (("mirror", "inverse gauche et droite"), ("revers", "frappe jouée à l'envers")):
        op = sub.add_parser(cmd, help=aide)
        op.add_argument("source")
        op.add_argument("dest")
        op.add_argument("--name", required=True)
    args = parser.parse_args(argv)
    with open(args.source, encoding="latin-1", newline="") as f:
        xf = parse(f.read())
    with open(args.dest, "w", encoding="latin-1", newline="") as f:
        f.write(write({"mirror": mirror, "revers": revers}[args.cmd](xf, args.name)))


if __name__ == "__main__":
    main()
