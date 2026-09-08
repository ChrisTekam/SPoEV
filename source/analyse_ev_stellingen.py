"""
Analyseert stellingen over elektrische auto's (Vraag 8a-8d) en maakt 3 figuren,
elk met de stellingen (Eens/Oneens/Ik weet het niet) op de y-as en gegroepeerde
balken per legenda-categorie:

  Figuur 1: <25 jaar / 25+ jaar               (Vraag_1_Leeftijd.csv)
  Figuur 2: GLO / VOJ / VOS / HBO/Universitair (Vraag_2_Opleiding.csv)
  Figuur 3: Paramaribo / Nickerie / Overige    (Vraag_3_District.csv)

Verwacht de volgende CSV's in dezelfde map als dit script:
  Vraag_1_Leeftijd.csv
  Vraag_2_Opleiding.csv
  Vraag_3_District.csv
  Vraag_8a_Stelling_batterij_levensduur.csv
  Vraag_8b_Stelling_schone_energie.csv
  Vraag_8c_Stelling_afstand_range.csv
  Vraag_8d_Stelling_duurzaamheid_prijs.csv
"""

import csv
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

DATA_DIR = Path(__file__).parent

# Arial indien beschikbaar, anders Liberation Sans (visueel identiek)
available_fonts = {f.name for f in fm.fontManager.ttflist}
if "Arial" in available_fonts:
    plt.rcParams["font.family"] = "Arial"
elif "Liberation Sans" in available_fonts:
    plt.rcParams["font.family"] = "Liberation Sans"
else:
    plt.rcParams["font.family"] = "sans-serif"

STELLING_FILES = {
    "Batterij levensduur": "Vraag_8a_Stelling_batterij_levensduur.csv",
    "Schone energie": "Vraag_8b_Stelling_schone_energie.csv",
    "Afstand/range": "Vraag_8c_Stelling_afstand_range.csv",
    "Duurzaamheid/prijs": "Vraag_8d_Stelling_duurzaamheid_prijs.csv",
}
STELLING_VOLLEDIG = {
    "Batterij levensduur": "De batterijen hebben een korte levensduur en zijn gekoppeld aan hoge vervangingskosten.",
    "Schone energie": "Elektrische auto's leveren bijdrage aan schone energie.",
    "Afstand/range": "De afstand die een volgeladen elektrische auto kan afleggen, haalt het niet bij de afstand die een voertuig met benzinemotor kan afleggen.",
    "Duurzaamheid/prijs": "De duurzaamheid van een elektrische auto op lange termijn weegt niet op de prijs van aankoop en onderhoud.",
}
OPTIE_ORDER = ["Eens", "Oneens", "Ik weet het niet"]

JONG_LABELS = {"Jonger dan 18", "Tussen 18 - 25"}
OPLEIDING_ORDER = ["GLO", "VOJ (MULO/LBO)", "VOS (VWO/HAVO/NATIN)", "HBO/ Universitair"]
OPLEIDING_SHORT = {
    "GLO": "GLO", "VOJ (MULO/LBO)": "VOJ",
    "VOS (VWO/HAVO/NATIN)": "VOS", "HBO/ Universitair": "HBO/Universitair",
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


def groepeer_district(d):
    return d if d in ("Paramaribo", "Nickerie") else "Overige Districten"


def plot_stelling(groep_indices, groep_kleuren, stelling_naam, antwoorden, filename):
    """1 figuur voor 1 stelling: y-as = Eens/Oneens/Ik weet het niet, gegroepeerd per legenda-categorie."""
    groepen = list(groep_indices.keys())
    n_per_groep = {g: len(idx) for g, idx in groep_indices.items()}

    y_labels = OPTIE_ORDER
    n_labels = len(y_labels)
    n_groepen = len(groepen)
    bar_h = 0.8 / n_groepen
    y = range(n_labels)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    max_pct = 0

    for gi, groep in enumerate(groepen):
        idx = groep_indices[groep]
        n_g = n_per_groep[groep]
        counts = Counter(antwoorden[i] for i in idx)
        pct = [(counts.get(optie, 0) / n_g * 100) if n_g else 0 for optie in y_labels]
        max_pct = max(max_pct, max(pct, default=0))
        offsets = [yi - 0.4 + bar_h * gi + bar_h / 2 for yi in y]
        bars = ax.barh(offsets, pct, height=bar_h, color=groep_kleuren[groep],
                        label=f"{groep} (n={n_g})")
        for bar, p in zip(bars, pct):
            if p > 0:
                ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                        f"{p:.0f}%", va="center", fontsize=9)

    ax.set_yticks(list(y))
    ax.set_yticklabels(y_labels, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel("% van respondenten binnen groep")
    ax.set_xlim(0, max_pct * 1.2)
    ax.set_title(STELLING_VOLLEDIG[stelling_naam], fontsize=11, wrap=True, pad=12)
    fig.suptitle(f"Stelling: {stelling_naam}", fontsize=14, fontweight="bold", y=1.0)
    ax.legend(loc="lower right", fontsize=9)

    fig.tight_layout()
    fig.savefig(DATA_DIR / filename, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    stelling_data = {naam: read_raw_answers(f) for naam, f in STELLING_FILES.items()}
    n = len(next(iter(stelling_data.values())))
    for naam, ans in stelling_data.items():
        assert len(ans) == n, f"Rijaantal klopt niet voor {naam}"

    leeftijd = read_raw_answers("Vraag_1_Leeftijd.csv")
    opleiding = read_raw_answers("Vraag_2_Opleiding.csv")
    district = read_raw_answers("Vraag_3_District.csv")
    assert len(leeftijd) == n and len(opleiding) == n and len(district) == n

    # Figuur 1: leeftijd
    leeftijd_idx = {
        "< 25 jaar": [i for i in range(n) if leeftijd[i] in JONG_LABELS],
        "25+ jaar": [i for i in range(n) if leeftijd[i] not in JONG_LABELS],
    }
    leeftijd_kleuren = {"< 25 jaar": "#2E86AB", "25+ jaar": "#E67E22"}

    # Figuur 2: opleiding
    opleiding_idx = {
        OPLEIDING_SHORT[niveau]: [i for i in range(n) if opleiding[i] == niveau]
        for niveau in OPLEIDING_ORDER
    }
    opleiding_idx = {k: v for k, v in opleiding_idx.items() if v}
    opleiding_kleuren_all = {"GLO": "#8E44AD", "VOJ": "#C0392B", "VOS": "#27AE60", "HBO/Universitair": "#2E86AB"}
    opleiding_kleuren = {k: opleiding_kleuren_all[k] for k in opleiding_idx}

    # Figuur 3: district
    district_idx = {"Paramaribo": [], "Nickerie": [], "Overige Districten": []}
    for i in range(n):
        district_idx[groepeer_district(district[i])].append(i)
    district_kleuren = {"Paramaribo": "#2E86AB", "Nickerie": "#E67E22", "Overige Districten": "#27AE60"}

    for stelling_naam in STELLING_FILES:
        antwoorden = stelling_data[stelling_naam]
        bestand_suffix = stelling_naam.lower().replace("/", "_").replace(" ", "_")

        plot_stelling(leeftijd_idx, leeftijd_kleuren, stelling_naam, antwoorden,
                      f"V8_{bestand_suffix}_leeftijd.png")
        plot_stelling(opleiding_idx, opleiding_kleuren, stelling_naam, antwoorden,
                      f"V8_{bestand_suffix}_opleiding.png")
        plot_stelling(district_idx, district_kleuren, stelling_naam, antwoorden,
                      f"V8_{bestand_suffix}_district.png")

    print(f"n={n}")
    print("12 PNG's opgeslagen: 4 stellingen x (leeftijd, opleiding, district)")


if __name__ == "__main__":
    main()
