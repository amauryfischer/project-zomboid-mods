import argparse
import re
import statistics

CONSOLE = "/mnt/c/Users/YOUR_NAME/Zomboid/console.txt"
LINE_RE = re.compile(r"\[KnoxCombat\] mesure (.*)")

# Références vanilla mesurées le 2026-09-18 (docs/tests/2026-09-etape-2-session.md)
VANILLA_MS = {"2handed": 649}


def parse(text):
    rows = []
    for line in text.splitlines():
        found = LINE_RE.search(line)
        if not found:
            continue
        row = dict(part.split("=", 1) for part in found.group(1).split() if "=" in part)
        row["dur"] = int(row["dur"])
        row["touche"] = row.get("touche") == "true"
        row["crit"] = row.get("crit") == "true"
        rows.append(row)
    return rows


def summarize(rows):
    groups = {}
    for row in rows:
        groups.setdefault((row.get("weapon", ""), row.get("kc", "")), []).append(row)
    summary = []
    for (weapon, kc), group in sorted(groups.items()):
        durs = [row["dur"] for row in group]
        summary.append({
            "weapon": weapon or "mains-nues",
            "kc": kc or "off",
            "n": len(group),
            "median": int(statistics.median(durs)),
            "mean": int(statistics.mean(durs)),
            "min": min(durs),
            "max": max(durs),
            "node_kc": sum(1 for row in group if row.get("node") == "kc"),
            "touche": sum(1 for row in group if row["touche"]),
            "crit": sum(1 for row in group if row["crit"]),
            "ls_autre": sum(1 for row in group if row.get("ls", "End") != "End"),
        })
    return summary


def report(summary):
    lines = ["arme         kc    n   médiane  moyenne  min-max     nœud KC  touchés  crit  ls≠End  vs vanilla"]
    for row in summary:
        ratio = ""
        reference = VANILLA_MS.get(row["weapon"])
        if reference:
            ratio = "%+d%%" % round(100 * (row["median"] - reference) / reference)
        lines.append("%-12s %-4s %4d %8d %8d %4d-%-6d %7d %8d %5d %7d  %s" % (
            row["weapon"], row["kc"], row["n"], row["median"], row["mean"], row["min"], row["max"],
            row["node_kc"], row["touche"], row["crit"], row["ls_autre"], ratio))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Résume les coups de mêlée mesurés par KnoxCombat")
    parser.add_argument("journal", nargs="?", default=CONSOLE, help="fichier console.txt du jeu")
    args = parser.parse_args()
    with open(args.journal, encoding="utf-8", errors="replace") as handle:
        rows = parse(handle.read())
    if not rows:
        print("aucune ligne de mesure : le jeu tourne-t-il en mode debug avec KnoxCombat actif ?")
        return
    print(report(summarize(rows)))
    print("\n%d coups mesurés" % len(rows))


if __name__ == "__main__":
    main()
