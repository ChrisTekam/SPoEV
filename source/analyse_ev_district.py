"""
Analyseert EV-enquêtedata per district (Vraag 3) en maakt 1 figuur per vraag
(V5, V6, V7), met een subplot per district. Balken krijgen elk een eigen kleur.

Verwacht de volgende CSV's in dezelfde map als dit script:
  Vraag_3_District.csv
  Vraag_5_Informatiebron_EV.csv
  Vraag_6_Bekende_EV_types.csv
  Vraag_7_Bekendheid_EV_termen_BEV_HEV.csv
"""

import csv
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

DATA_DIR = Path(__file__).parent

GROEP_ORDER = ["Paramaribo", "Nickerie", "Overige Districten"]
GROEP_KLEUREN = {"Paramaribo": "#2E86AB", "Nickerie": "#E67E22", "Overige Districten": "#27AE60"}


def groepeer_district(d):
    return d if d in ("Paramaribo", "Nickerie") else "Overige Districten"

# Arial indien beschikbaar, anders Liberation Sans (visueel identiek)
available_fonts = {f.name for f in fm.fontManager.ttflist}
if "Arial" in available_fonts:
    plt.rcParams["font.family"] = "Arial"
elif "Liberation Sans" in available_fonts:
    plt.rcParams["font.family"] = "Liberation Sans"
else:
    plt.rcParams["font.family"] = "sans-serif"

SHORT_LABELS = {
    # V5
    "Social media (Zoals instagram, Facebook of Linkedin)": "Social media",
    "Zoekmachines (Zoals Google)": "Zoekmachines",
    "Familie, vrienden of kennissen": "Familie/vrienden",
    "Nieuwssites en blogs": "Nieuwssites",
    "TV en Radio": "TV/Radio",
    "Ik heb geen specifieke bronnen": "Geen bron",
    # V6
    "Elektrische Fietsen (E-bike)": "Elektrische fietsen",
    "Elektrische Motorfiets (E-Moto)": "Elektrische motorfiets",
    "Elektrische Auto's (Vb: BYD, Toyota Prius, Tesla, Cyber trucks)": "Elektrische auto's",
    "Elektrische Bussen": "Elektrische bussen",
}

V7_LABELS = {
    "1": "1 - Niet bekend",
    "2": "2 - Enigszins onbekend",
    "3": "3 - Neutraal",
    "4": "4 - Enigszins bekend",
    "5": "5 - Zeer bekend",
}

COLOR_CYCLE = ["#2E86AB", "#E67E22", "#27AE60", "#C0392B", "#8E44AD", "#F1C40F"]


def read_raw_answers(filename):
    """Leest alleen het 'Ruwe_antwoorden' blok (tot de lege regel voor de samenvatting)."""
    path = DATA_DIR / filename
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)

    start = next(i for i, r in enumerate(rows) if r and r[0].strip() == "Ruwe_antwoorden") + 1

    answers = []
    for r in rows[start:]:
        if not r or r[0].strip() == "":
            break
        if r[0].strip() == "Antwoordoptie":
            break
        answers.append(r[0])
    return answers


def split_multi(answer):
    return [a.strip() for a in answer.split(";") if a.strip()]


def shorten(label):
    return SHORT_LABELS.get(label, label)


def count_labels(answers, multi=True):
    counter = Counter()
    n = len(answers)
    for a in answers:
        labels = split_multi(a) if multi else [a.strip()]
        for lab in labels:
            counter[shorten(lab)] += 1
    return counter, n


def save_question_figure(answers_per_groep, n_per_groep, suptitle, filename, multi=True, order=None, small_labels=False):
    counts_per_groep = {g: count_labels(answers_per_groep[g], multi=multi)[0] for g in GROEP_ORDER}

    if order:
        labels = [l for l in order if any(l in counts_per_groep[g] for g in GROEP_ORDER)]
    else:
        totaal = Counter()
        for g in GROEP_ORDER:
            totaal.update(counts_per_groep[g])
        labels = [l for l, _ in totaal.most_common()]

    n_labels = len(labels)
    n_groepen = len(GROEP_ORDER)
    bar_h = 0.8 / n_groepen
    y = range(n_labels)

    fig, ax = plt.subplots(figsize=(11, 0.9 * n_labels + 1.5))

    max_pct = 0
    for gi, groep in enumerate(GROEP_ORDER):
        n_g = n_per_groep[groep]
        pct = [(counts_per_groep[groep].get(l, 0) / n_g * 100) if n_g else 0 for l in labels]
        max_pct = max(max_pct, max(pct, default=0))
        offsets = [yi - 0.4 + bar_h * gi + bar_h / 2 for yi in y]
        bars = ax.barh(offsets, pct, height=bar_h, color=GROEP_KLEUREN[groep],
                        label=f"{groep} (n={n_g})")
        for bar, p in zip(bars, pct):
            if p > 0:
                ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                        f"{p:.0f}%", va="center", fontsize=8)

    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=8 if small_labels else 10)
    ax.invert_yaxis()
    ax.set_xlabel("% van respondenten binnen groep")
    ax.set_xlim(0, max_pct * 1.2)
    ax.set_title(suptitle, fontsize=14, fontweight="bold")
    ax.legend(loc="lower right", fontsize=9)

    fig.tight_layout()
    fig.savefig(DATA_DIR / filename, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    district = read_raw_answers("Vraag_3_District.csv")
    v5 = read_raw_answers("Vraag_5_Informatiebron_EV.csv")
    v6 = read_raw_answers("Vraag_6_Bekende_EV_types.csv")
    v7 = read_raw_answers("Vraag_7_Bekendheid_EV_termen_BEV_HEV.csv")

    n = len(district)
    assert len(v5) == n and len(v6) == n and len(v7) == n, "Rijaantallen komen niet overeen tussen bestanden"

    idx_per_groep = {g: [] for g in GROEP_ORDER}
    for i in range(n):
        idx_per_groep[groepeer_district(district[i].strip())].append(i)

    n_per_groep = {g: len(idx) for g, idx in idx_per_groep.items()}
    v7_order = ["1 - Niet bekend", "2 - Enigszins onbekend", "3 - Neutraal", "4 - Enigszins bekend", "5 - Zeer bekend"]

    v5_per_g = {g: [v5[i] for i in idx] for g, idx in idx_per_groep.items()}
    v6_per_g = {g: [v6[i] for i in idx] for g, idx in idx_per_groep.items()}
    v7_per_g = {g: [V7_LABELS.get(v7[i].strip(), v7[i].strip()) for i in idx] for g, idx in idx_per_groep.items()}

    save_question_figure(v5_per_g, n_per_groep, "V5: Informatiebron EV's per district", "V5_informatiebron_district.png", multi=True)
    save_question_figure(v6_per_g, n_per_groep, "V6: Bekende EV-types per district", "V6_ev_types_district.png", multi=True)
    save_question_figure(v7_per_g, n_per_groep, "V7: Bekendheid BEV/HEV termen per district", "V7_bekendheid_district.png", multi=False, order=v7_order, small_labels=True)

    for g, idx in idx_per_groep.items():
        print(f"{g}: n={len(idx)}")
    print("3 PNG's opgeslagen: V5/V6/V7 per district")


if __name__ == "__main__":
    main()
