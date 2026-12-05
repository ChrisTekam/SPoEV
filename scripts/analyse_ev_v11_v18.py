"""
Analyseert Vraag 11 t/m 18 en maakt per vraag 4 figuren (leeftijd, district,
opleiding, transport) = 32 figuren totaal. Gegroepeerde staafdiagrammen,
zonder witruimte bij ontbrekende opties (dynamische bar-hoogte per y-categorie).

Verwacht in dezelfde map:
  Vraag_1_Leeftijd.csv, Vraag_2_Opleiding.csv, Vraag_3_District.csv,
  Vraag_4_Huidig_transport.csv, Vraag_11..18_*.csv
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

SHORT_LABELS = {
    # V12
    "Benzine besparing": "Benzinebesparing",
    "Geluidloze rijervaring": "Geluidloos rijden",
    "Ik wil geen EV aanschaffen": "Wil geen EV",
    "Lage onderhoudskosten": "Lage onderhoudskosten",
    "Milieuvriendelijkheid": "Milieuvriendelijk",
    "Moderne technologie": "Moderne technologie",
    # V13
    "Angst voor levensduur": "Angst levensduur",
    "De huidige wegenstructuur": "Wegenstructuur",
    "De onderhoudskosten": "Onderhoudskosten",
    "Een hoge aanschafprijs": "Hoge aanschafprijs",
    "Het gebrek aan oplaadmogelijkheden": "Gebrek oplaadpunten",
    # V14
    "Hybride elektrische auto (HEV)": "HEV (hybride)",
    "Volledig elektrische auto (BEV)": "BEV (volledig elektrisch)",
    # V15
    "Geen extra betaling": "Geen extra",
    "5% - 10% Meer": "5-10% meer",
    "10% - 20% Meer": "10-20% meer",
    "Meer dan 20%": ">20% meer",
    # V16
    "Minder dan $20.000 (Tweedehandse modellen)": "<$20.000",
    "Tussen $20.000 en $30.000 (Compacte modellen)": "$20-30k",
    "Tussen $30.000 en $50.000 (Gezinswagens/ grotere modellen)": "$30-50k",
    "Meer dan $50.000 (High performance modellen)": ">$50.000",
    # V17
    "Aan huis opladen": "Thuis opladen",
    "Grotere oplaad centra op locaties met hoog publiek bezoek (zoals IMS/ Hermitage mall)": "Oplaadcentra publiek",
    "Installatie van laadpalen langs de weg": "Laadpalen langs weg",
    "Tenminste ook aan de oost-west verbinding": "Oost-west verbinding",
    "Verschillende districten  en de wegen er naartoe": "Meer districten",
    "Ik ben contra vn dit alles dus geen suggesties": "Tegen EV",
    "Ik support geen EV": "Tegen EV",
    # V18
    "Beschikbaarheid van onderhoudsmonteurs die gespecialiseerd zijn in EV's": "EV-monteurs",
    "Betere infrastructuur": "Betere infrastructuur",
    "Dat de Surinaamse overheid subsidies moet geven aan de bedrijven die de EV’s laten importeren": "Subsidie bedrijven",
    "Dat de Surinaamse overheid subsidies moet geven aan de mensen die een EV wilen kopen": "Subsidie kopers",
    "Goede oplaadmogelijkheden in elk district": "Oplaadpunten overal",
    "Lagere kostprijs van elektriciteit": "Lagere stroomprijs",
    "Wet en regels maken voor een veilig verkeer": "Verkeersregels",
    "Geen ev": "Tegen EV",
    "Het gros vd bevolking kan zich geen EV veroorloven.": "Te duur voor bevolking",
}

V11_ORDER = ["1", "2", "3", "4", "5"]
V11_LABEL = {
    "1": "1 - Helemaal niet bereid",
    "2": "2 - Enigszins niet bereid",
    "3": "3 - Neutraal",
    "4": "4 - Enigszins bereid",
    "5": "5 - Bereid",
}

# fname_base, bestand, titel, subtitel, multi?, order (None=auto top-N)
VRAGEN = [
    ("V11_bereidheid_aanpassen", "Vraag_11_Bereidheid_aanpassen_transport.csv", "V11: Bereidheid aan te passen",
     "In hoeverre bent u bereid uw transport aan te passen voor een duurzamer Suriname?",
     False, [V11_LABEL[k] for k in V11_ORDER]),
    ("V12_redenen_wel", "Vraag_12_Redenen_wel_EV.csv", "V12: Redenen wel EV",
     "Waarom zou u wel een elektrische auto willen aanschaffen? (Meerdere keuzes mogelijk)", True, None),
    ("V13_redenen_niet", "Vraag_13_Redenen_geen_EV.csv", "V13: Redenen geen EV",
     "Waarom zou u geen elektrische auto willen aanschaffen? (Meerdere keuzes mogelijk)", True, None),
    ("V14_type_ev", "Vraag_14_Gewenste_EV_type.csv", "V14: Gewenst EV-type",
     "Welke elektrische auto zou u willen aanschaffen?", False, None),
    ("V15_extra_betalen", "Vraag_15_Extra_bedrag_tov_benzineauto.csv", "V15: Bereidheid extra betalen",
     "Hoeveel extra t.o.v. een benzineauto van dezelfde klasse zou u willen betalen?", False,
     ["Geen extra", "5-10% meer", "10-20% meer", ">20% meer"]),
    ("V16_budget", "Vraag_16_Budget_EV.csv", "V16: Budget EV",
     "Hoeveel bent u bereid te betalen voor een elektrische auto?", False,
     ["<$20.000", "$20-30k", "$30-50k", ">$50.000"]),
    ("V17_oplaad_toegankelijkheid", "Vraag_17_Gewenste_oplaadtoegankelijkheid.csv", "V17: Oplaadtoegankelijkheid",
     "Welke toegankelijkheid tot het opladen van EV's zou u willen zien? (Meerdere keuzes mogelijk)", True, None),
    ("V18_stimulans", "Vraag_18_Benodigde_stimulansen.csv", "V18: Stimuleringsmaatregelen",
     "Wat moet er in Suriname gedaan worden om EV's te stimuleren? (Meerdere keuzes mogelijk)", True, None),
]

TOP_N_MULTI = 6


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


def groepeer_district(d):
    return d if d in ("Paramaribo", "Nickerie") else "Overige Districten"


def wrap_text(text, width=70):
    return "\n".join(textwrap.wrap(text, width=width))


def split_multi(val):
    return [shorten(v.strip()) for v in val.split(";") if v.strip()]


V17_EXCLUDE = {"Meer districten", "Oost-west verbinding"}


def bepaal_labels(antwoorden, multi, order, exclude=None):
    if order:
        return order
    totaal = Counter()
    for v in antwoorden:
        if not v:
            continue
        for lab in (split_multi(v) if multi else [shorten(v)]):
            if exclude and lab in exclude:
                continue
            totaal[lab] += 1
    return [l for l, _ in totaal.most_common(TOP_N_MULTI if multi else None)]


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
            aantal = 0
            for i in idx:
                v = antwoorden[i]
                if not v:
                    continue
                labs = map_answer(v)
                if optie in labs:
                    aantal += 1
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
    cyc = ["#2E86AB", "#E67E22", "#27AE60", "#C0392B", "#8E44AD", "#F1C40F"]
    transport_kleuren = {k: cyc[i % len(cyc)] for i, k in enumerate(transport_idx)}

    groeperingen = [
        ("leeftijd", leeftijd_idx, leeftijd_kleuren),
        ("district", district_idx, district_kleuren),
        ("opleiding", opleiding_idx, opleiding_kleuren),
        ("transport", transport_idx, transport_kleuren),
    ]

    for fname_base, bestand, titel, subtitel, multi, order in VRAGEN:
        antwoorden = read_raw_answers(bestand)
        assert len(antwoorden) == n, f"Rijaantal klopt niet voor {bestand}"
        y_labels = bepaal_labels(antwoorden, multi, order, exclude=V17_EXCLUDE if fname_base == "V17_oplaad_toegankelijkheid" else None)
        value_map = V11_LABEL if fname_base == "V11_bereidheid_aanpassen" else None
        for suffix, idx_dict, kleuren in groeperingen:
            plot_grouped_bar(idx_dict, kleuren, titel, subtitel, antwoorden,
                              f"{fname_base}_{suffix}.png", multi, y_labels, value_map=value_map,
                              small_labels=(fname_base == "V11_bereidheid_aanpassen"))

    print(f"n={n}")
    print(f"{len(VRAGEN) * 4} PNG's opgeslagen: V11-V18 x (leeftijd, district, opleiding, transport)")


if __name__ == "__main__":
    main()
