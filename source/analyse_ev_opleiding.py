"""
Analyseert EV-enquêtedata (V5, V6, V7) met opleidingsniveau als legenda
-> 3 losse figuren, elk met gegroepeerde staven per opleidingsniveau.

Verwacht in dezelfde map:
  Vraag_2_Opleiding.csv, Vraag_5_Informatiebron_EV.csv,
  Vraag_6_Bekende_EV_types.csv, Vraag_7_Bekendheid_EV_termen_BEV_HEV.csv
"""

import csv
import textwrap
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

DATA_DIR = Path(__file__).parent

available_fonts = {f.name for f in fm.fontManager.ttflist}
plt.rcParams["font.family"] = "Arial" if "Arial" in available_fonts else (
    "Liberation Sans" if "Liberation Sans" in available_fonts else "sans-serif")

OPLEIDING_ORDER = ["GLO", "VOJ (MULO/LBO)", "VOS (VWO/HAVO/NATIN)", "HBO/ Universitair"]
OPLEIDING_SHORT = {"GLO": "GLO", "VOJ (MULO/LBO)": "VOJ", "VOS (VWO/HAVO/NATIN)": "VOS", "HBO/ Universitair": "HBO/Universitair"}
OPLEIDING_KLEUREN = {"GLO": "#8E44AD", "VOJ": "#C0392B", "VOS": "#27AE60", "HBO/Universitair": "#2E86AB"}

SHORT_LABELS = {
    "Social media (Zoals instagram, Facebook of Linkedin)": "Social media",
    "Zoekmachines (Zoals Google)": "Zoekmachines",
    "Familie, vrienden of kennissen": "Familie/vrienden",
    "Nieuwssites en blogs": "Nieuwssites",
    "TV en Radio": "TV/Radio",
    "Ik heb geen specifieke bronnen": "Geen bron",
    "Elektrische Fietsen (E-bike)": "Elektrische fietsen",
    "Elektrische Motorfiets (E-Moto)": "Elektrische motorfiets",
    "Elektrische Auto's (Vb: BYD, Toyota Prius, Tesla, Cyber trucks)": "Elektrische auto's",
    "Elektrische Bussen": "Elektrische bussen",
}

V7_LABEL = {
    "1": "1 - Niet bekend",
    "2": "2 - Enigszins onbekend",
    "3": "3 - Neutraal",
    "4": "4 - Enigszins bekend",
    "5": "5 - Zeer bekend",
}
V7_ORDER = [V7_LABEL[k] for k in ["1", "2", "3", "4", "5"]]

VRAGEN = [
    ("V5_informatiebron", "Vraag_5_Informatiebron_EV.csv", "V5: Informatiebron EV's",
     "Waar haalt u informatie over EV's vandaan? (Meerdere keuzes mogelijk)", True, None),
    ("V6_ev_types", "Vraag_6_Bekende_EV_types.csv", "V6: Bekende EV-types",
     "Welke EV's zijn voor u bekend? (Meerdere keuzes mogelijk)", True, None),
    ("V7_bekendheid_termen", "Vraag_7_Bekendheid_EV_termen_BEV_HEV.csv", "V7: Bekendheid BEV/HEV",
     "Hoe bekend bent u met de termen BEV en HEV?", False, V7_ORDER),
]


def read_raw_answers(filename):
    path = DATA_DIR / filename
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    start = next(i for i, r in enumerate(rows) if r and r[0].strip() == "Ruwe_antwoorden") + 1
    answers = []
    for r in rows[start:]:
        if not r or r[0].strip() == "" or r[0].strip() == "Antwoordoptie":
            break
        answers.append(r[0].strip())
    return answers


def shorten(label):
    return SHORT_LABELS.get(label, label)


def wrap_text(text, width=70):
    return "\n".join(textwrap.wrap(text, width=width))


def split_multi(val):
    return [shorten(v.strip()) for v in val.split(";") if v.strip()]


def bepaal_labels(antwoorden, multi, order):
    if order:
        return order
    totaal = Counter()
    for v in antwoorden:
        if not v:
            continue
        for lab in (split_multi(v) if multi else [shorten(v)]):
            totaal[lab] += 1
    return [l for l, _ in totaal.most_common()]


def plot_grouped_bar(groep_indices, groep_kleuren, titel, subtitel, antwoorden, filename, multi, y_labels, value_map=None, small_labels=False):
    groepen = list(groep_indices.keys())
    n_per_groep = {g: len(idx) for g, idx in groep_indices.items()}
    n_totaal = sum(n_per_groep.values())
    max_bar_h = 0.8 / len(groepen)

    def map_answer(v):
        if value_map:
            return [value_map.get(v, v)]
        return split_multi(v) if multi else [shorten(v)]

    pct_per_optie = []
    for optie in y_labels:
        rij = []
        for groep in groepen:
            idx = groep_indices[groep]
            n_g = n_per_groep[groep]
            if n_g == 0:
                rij.append((groep, 0))
                continue
            aantal = sum(1 for i in idx if antwoorden[i] and optie in map_answer(antwoorden[i]))
            rij.append((groep, aantal / n_g * 100))
        pct_per_optie.append(rij)

    max_pct = max((p for rij in pct_per_optie for _, p in rij), default=1) or 1
    fig, ax = plt.subplots(figsize=(9.5, 0.9 * len(y_labels) + 2))

    legend_handles = {}
    for yi, rij in enumerate(pct_per_optie):
        actieve = [(g, p) for g, p in rij if p > 0]
        k = len(actieve)
        if k == 0:
            continue
        bar_h = min(max_bar_h, 0.8 / k)
        start = -0.4 + (0.8 - bar_h * k) / 2
        fs = 8 if bar_h > 0.09 else 6.5
        for j, (groep, p) in enumerate(actieve):
            offset = yi + start + bar_h * j + bar_h / 2
            bar = ax.barh(offset, p, height=bar_h, color=groep_kleuren[groep])[0]
            ax.text(bar.get_width() + max_pct * 0.015, bar.get_y() + bar.get_height() / 2,
                    f"{p:.0f}%", va="center", fontsize=fs)
            legend_handles[groep] = bar

    ax.set_yticks(range(len(y_labels)))
    ax.set_yticklabels(y_labels, fontsize=8 if small_labels else 10)
    ax.invert_yaxis()
    ax.set_xlabel("% van respondenten binnen groep")
    ax.set_xlim(0, max_pct * 1.2)
    fig.suptitle(f"{titel}  (n={n_totaal})", fontsize=13, fontweight="bold", y=0.99)
    ax.set_title(wrap_text(subtitel), fontsize=13, pad=12, loc="center")
    ax.legend([legend_handles[g] for g in groepen if g in legend_handles],
              [f"{g} (n={n_per_groep[g]})" for g in groepen if g in legend_handles],
              loc="lower right", fontsize=9)

    fig.tight_layout(rect=[0, 0, 1, 0.90])
    fig.savefig(DATA_DIR / filename, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    opleiding = read_raw_answers("Vraag_2_Opleiding.csv")
    n = len(opleiding)

    opleiding_idx = {OPLEIDING_SHORT[niv]: [i for i in range(n) if opleiding[i] == niv] for niv in OPLEIDING_ORDER}
    opleiding_idx = {k: v for k, v in opleiding_idx.items() if v}
    opleiding_kleuren = {k: OPLEIDING_KLEUREN[k] for k in opleiding_idx}

    for fname_base, bestand, titel, subtitel, multi, order in VRAGEN:
        antwoorden = read_raw_answers(bestand)
        assert len(antwoorden) == n, f"Rijaantal klopt niet voor {bestand}"
        y_labels = bepaal_labels(antwoorden, multi, order)
        value_map = V7_LABEL if fname_base == "V7_bekendheid_termen" else None
        plot_grouped_bar(opleiding_idx, opleiding_kleuren, titel, subtitel, antwoorden,
                          f"{fname_base}_opleiding.png", multi, y_labels, value_map=value_map,
                          small_labels=(fname_base == "V7_bekendheid_termen"))

    print(f"n={n}")
    print("3 PNG's opgeslagen: V5/V6/V7 met opleiding als legenda")


if __name__ == "__main__":
    main()
