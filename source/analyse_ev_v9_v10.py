"""
Analyseert Vraag 9 (wegen geschikt) en Vraag 10 (rijden bij wateroverlast) en
maakt per vraag 4 figuren (elk met eigen legenda-groepering) = 8 figuren totaal.
Y-as: Ja / Nee / Misschien-afhankelijk.

Groeperingen:
  - Leeftijd:   <25 jaar / 25+ jaar
  - District:   Paramaribo / Nickerie / Overige Districten
  - Opleiding:  GLO / VOJ / VOS / HBO-Universitair
  - Transport:  huidige vervoerswijze (Vraag 4)

Verwacht in dezelfde map:
  Vraag_1_Leeftijd.csv, Vraag_2_Opleiding.csv, Vraag_3_District.csv,
  Vraag_4_Huidig_transport.csv, Vraag_9_Wegen_geschikt.csv,
  Vraag_10_Rijden_bij_wateroverlast.csv
"""

import csv
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

DATA_DIR = Path(__file__).parent

available_fonts = {f.name for f in fm.fontManager.ttflist}
plt.rcParams["font.family"] = "Arial" if "Arial" in available_fonts else (
    "Liberation Sans" if "Liberation Sans" in available_fonts else "sans-serif")

LEEFTIJD_ORDER = ["Jonger dan 18", "Tussen 18 - 25", "Tussen 26 - 35", "Tussen 36 - 50", "Tussen 51 - 65"]
LEEFTIJD_KLEUREN = {
    "Jonger dan 18": "#8E44AD", "Tussen 18 - 25": "#2E86AB", "Tussen 26 - 35": "#27AE60",
    "Tussen 36 - 50": "#E67E22", "Tussen 51 - 65": "#C0392B",
}
OPLEIDING_ORDER = ["GLO", "VOJ (MULO/LBO)", "VOS (VWO/HAVO/NATIN)", "HBO/ Universitair"]
OPLEIDING_SHORT = {"GLO": "GLO", "VOJ (MULO/LBO)": "VOJ", "VOS (VWO/HAVO/NATIN)": "VOS", "HBO/ Universitair": "HBO/Universitair"}
TRANSPORT_SHORT = {
    "Openbaar vervoer (Bus/taxi)": "Openbaar vervoer",
    "Elektrische fiets (E-Bike)": "E-fiets",
    "Geen eigen vervoer": "Geen vervoer",
}
OPTIE_ORDER = ["Ja", "Nee", "Misschien/afhankelijk"]

VRAGEN = {
    "V9_wegen_geschikt": ("Vraag_9_Wegen_geschikt.csv", "V9: Wegen geschikt",
                          "Zijn de wegen in Suriname geschikt voor het rijden van elektrische auto's naar uw mening?"),
    "V10_rijden_wateroverlast": ("Vraag_10_Rijden_bij_wateroverlast.csv", "V10: Rijden bij wateroverlast",
                                  "Denkt u dat u een elektrische auto kan rijden als de wegen onder water zijn?"),
}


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


def groepeer_ja_nee(val):
    low = val.lower()
    if low.startswith("ja"):
        return "Ja"
    if low.startswith("nee"):
        return "Nee"
    return "Misschien/afhankelijk"


def groepeer_district(d):
    return d if d in ("Paramaribo", "Nickerie") else "Overige Districten"


def wrap_text(text, width=70):
    import textwrap
    return "\n".join(textwrap.wrap(text, width=width))


def plot_stelling(groep_indices, groep_kleuren, titel, subtitel, antwoorden, filename):
    groepen = list(groep_indices.keys())
    n_per_groep = {g: len(idx) for g, idx in groep_indices.items()}
    n_totaal = sum(n_per_groep.values())

    y_labels = OPTIE_ORDER
    n_groepen = len(groepen)
    max_bar_h = 0.8 / n_groepen
    y = range(len(y_labels))

    # per y-categorie: percentages per groep, alleen groepen met >0% behouden en aaneengesloten getekend
    pct_per_optie = []
    for optie in y_labels:
        rij = []
        for groep in groepen:
            idx = groep_indices[groep]
            n_g = n_per_groep[groep]
            counts = Counter(groepeer_ja_nee(antwoorden[i]) for i in idx)
            p = (counts.get(optie, 0) / n_g * 100) if n_g else 0
            rij.append((groep, p))
        pct_per_optie.append(rij)

    fig, ax = plt.subplots(figsize=(9.5, 5))
    max_pct = max(p for rij in pct_per_optie for _, p in rij)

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

    ax.set_yticks(list(y))
    ax.set_yticklabels(y_labels, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel("% van respondenten binnen groep")
    ax.set_xlim(0, max_pct * 1.2)
    fig.suptitle(f"{titel}  (n={n_totaal})", fontsize=13, fontweight="bold", y=0.98)
    ax.set_title(wrap_text(subtitel), fontsize=13, pad=12, loc="center")
    ax.legend([legend_handles[g] for g in groepen if g in legend_handles],
              [f"{g} (n={n_per_groep[g]})" for g in groepen if g in legend_handles],
              loc="lower right", fontsize=9)

    fig.tight_layout(rect=[0, 0, 1, 0.90])
    fig.savefig(DATA_DIR / filename, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    leeftijd = read_raw_answers("Vraag_1_Leeftijd.csv")
    opleiding = read_raw_answers("Vraag_2_Opleiding.csv")
    district = read_raw_answers("Vraag_3_District.csv")
    transport = read_raw_answers("Vraag_4_Huidig_transport.csv")

    n = len(leeftijd)

    leeftijd_idx = {cat: [i for i in range(n) if leeftijd[i] == cat] for cat in LEEFTIJD_ORDER}
    leeftijd_idx = {k: v for k, v in leeftijd_idx.items() if v}
    leeftijd_kleuren = {k: LEEFTIJD_KLEUREN[k] for k in leeftijd_idx}

    district_idx = {"Paramaribo": [], "Nickerie": [], "Overige Districten": []}
    for i in range(n):
        district_idx[groepeer_district(district[i])].append(i)
    district_kleuren = {"Paramaribo": "#2E86AB", "Nickerie": "#E67E22", "Overige Districten": "#27AE60"}

    opleiding_idx = {OPLEIDING_SHORT[niv]: [i for i in range(n) if opleiding[i] == niv] for niv in OPLEIDING_ORDER}
    opleiding_idx = {k: v for k, v in opleiding_idx.items() if v}
    opleiding_kleuren_all = {"GLO": "#8E44AD", "VOJ": "#C0392B", "VOS": "#27AE60", "HBO/Universitair": "#2E86AB"}
    opleiding_kleuren = {k: opleiding_kleuren_all[k] for k in opleiding_idx}

    transport_labels = sorted(set(transport))
    transport_idx = {TRANSPORT_SHORT.get(t, t): [i for i in range(n) if transport[i] == t] for t in transport_labels}
    transport_kleuren_cyc = ["#2E86AB", "#E67E22", "#27AE60", "#C0392B", "#8E44AD", "#F1C40F"]
    transport_kleuren = {k: transport_kleuren_cyc[i % len(transport_kleuren_cyc)] for i, k in enumerate(transport_idx)}

    groeperingen = [
        ("leeftijd", leeftijd_idx, leeftijd_kleuren),
        ("district", district_idx, district_kleuren),
        ("opleiding", opleiding_idx, opleiding_kleuren),
        ("transport", transport_idx, transport_kleuren),
    ]

    for fname_base, (bestand, titel, subtitel) in VRAGEN.items():
        antwoorden = read_raw_answers(bestand)
        assert len(antwoorden) == n, f"Rijaantal klopt niet voor {bestand}"
        for suffix, idx_dict, kleuren in groeperingen:
            plot_stelling(idx_dict, kleuren, titel, subtitel, antwoorden, f"{fname_base}_{suffix}.png")

    print(f"n={n}")
    print("8 PNG's opgeslagen: V9/V10 x (leeftijd, district, opleiding, transport)")


if __name__ == "__main__":
    main()
