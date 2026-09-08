"""
Analyseert alle vragen (behalve vraag 19, vrije tekst) uit form_results_110.csv
en maakt per vraag 1 grafiek (n=110, geen legenda nodig).

Grafiektype per vraag:
  - Single-select met weinig opties      -> taartdiagram
  - Single-select/Likert met veel opties -> staafdiagram (1 kleur)
  - Multi-select (meerdere keuzes)       -> staafdiagram (1 kleur)
  - Open tekst (12, 13)                  -> top-antwoorden als staafdiagram

Verwacht form_results_110.csv in dezelfde map als dit script.
"""

import csv
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

DATA_DIR = Path(__file__).parent
CSV_FILE = "form_results_110.csv"

available_fonts = {f.name for f in fm.fontManager.ttflist}
if "Arial" in available_fonts:
    plt.rcParams["font.family"] = "Arial"
elif "Liberation Sans" in available_fonts:
    plt.rcParams["font.family"] = "Liberation Sans"
else:
    plt.rcParams["font.family"] = "sans-serif"

COLOR = "#2E86AB"

# col_index: (bestandsnaam, korte titel, subtitel/stelling, type, multi?, short_labels, order)
SHORT = {
    # V4 transport
    "Openbaar vervoer (Bus/taxi)": "Openbaar vervoer",
    "Elektrische fiets (E-Bike)": "E-fiets",
    "Geen eigen vervoer": "Geen vervoer",
    # V5 informatiebron
    "Social media (Zoals instagram, Facebook of Linkedin)": "Social media",
    "Zoekmachines (Zoals Google)": "Zoekmachines",
    "Familie, vrienden of kennissen": "Familie/vrienden",
    "Nieuwssites en blogs": "Nieuwssites",
    "TV en Radio": "TV/Radio",
    "Ik heb geen specifieke bronnen": "Geen bron",
    # V6 EV-types
    "Elektrische Fietsen (E-bike)": "Elektrische fietsen",
    "Elektrische Motorfiets (E-Moto)": "Elektrische motorfiets",
    "Elektrische Auto's (Vb: BYD, Toyota Prius, Tesla, Cyber trucks)": "Elektrische auto's",
    "Elektrische Bussen": "Elektrische bussen",
    # V9/V10 open, groeperen we apart
    # V12 wel-redenen
    "Ik wil geen EV aanschaffen": "Wil geen EV",
    # V13 geen-redenen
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
    "Ik support geen EV": "Tegen EV",
    "Het gros vd bevolking kan zich geen EV veroorloven.": "Te duur voor bevolking",
}

V7_ORDER = ["1", "2", "3", "4", "5"]
V7_LABEL = {
    "1": "1 - Niet bekend",
    "2": "2 - Enigszins onbekend",
    "3": "3 - Neutraal",
    "4": "4 - Enigszins bekend",
    "5": "5 - Zeer bekend",
}

V11_ORDER = ["1", "2", "3", "4", "5"]
V11_LABEL = {
    "1": "1 - Helemaal niet bereid",
    "2": "2 - Enigszins niet bereid",
    "3": "3 - Neutraal",
    "4": "4 - Enigszins bereid",
    "5": "5 - Bereid",
}


def shorten(label):
    return SHORT.get(label.strip(), label.strip())


def load_data():
    path = DATA_DIR / CSV_FILE
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    header, data = rows[0], rows[1:]
    return header, data


def count_column(data, col, multi=False, group_ja_nee=False):
    n = len(data)
    counter = Counter()
    for r in data:
        val = r[col].strip()
        if not val:
            continue
        if group_ja_nee:
            low = val.lower()
            if low.startswith("ja"):
                lab = "Ja"
            elif low.startswith("nee"):
                lab = "Nee"
            else:
                lab = "Misschien/afhankelijk"
            counter[lab] += 1
        elif multi:
            for v in val.split(";"):
                v = v.strip()
                if v:
                    counter[shorten(v)] += 1
        else:
            counter[shorten(val)] += 1
    return counter, n


def wrap_text(text, width=70):
    import textwrap
    return "\n".join(textwrap.wrap(text, width=width))


def plot_bar(counts, n, title, subtitle, filename, order=None, top_n=None, small_labels=False):
    if order:
        labels = [l for l in order if l in counts]
    else:
        labels = [l for l, _ in counts.most_common(top_n)]
    values = [counts[l] for l in labels]
    pct = [v / n * 100 for v in values]

    fig, ax = plt.subplots(figsize=(9, 0.6 * len(labels) + 2.2))
    bars = ax.barh(labels, pct, color=COLOR)
    ax.invert_yaxis()
    ax.set_xlabel("% van respondenten")
    ax.set_xlim(0, max(pct) * 1.2 if pct else 1)
    fig.suptitle(f"{title}  (n={n})", fontsize=13, fontweight="bold", y=0.98)
    ax.set_title(wrap_text(subtitle), fontsize=13, pad=12, loc="center")

    if small_labels:
        ax.tick_params(axis="y", labelsize=8)

    for bar, val, p in zip(bars, values, pct):
        ax.text(bar.get_width() + max(pct) * 0.015, bar.get_y() + bar.get_height() / 2,
                 f"{val} ({p:.0f}%)", va="center", fontsize=9)

    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(DATA_DIR / filename, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_pie(counts, n, title, subtitle, filename, order=None):
    if order:
        labels = [l for l in order if l in counts]
    else:
        labels = [l for l, _ in counts.most_common()]
    values = [counts[l] for l in labels]

    fig = plt.figure(figsize=(8, 5.6))
    ax = fig.add_axes([0.05, 0.03, 0.62, 0.85])  # [left, bottom, width, height] - taart dicht onder subtitel
    colors = plt.cm.Blues_r([0.35 + 0.55 * i / max(len(labels) - 1, 1) for i in range(len(labels))])
    wedges, _, _ = ax.pie(values, autopct=lambda p: f"{p:.0f}%\n({round(p*n/100)})",
                           colors=colors, startangle=90, textprops={"fontsize": 10})
    ax.legend(wedges, labels, loc="center left", bbox_to_anchor=(1.05, 0.5), fontsize=10)
    fig.suptitle(f"{title}  (n={n})", fontsize=13, fontweight="bold", y=0.97)
    fig.text(0.42, 0.90, wrap_text(subtitle, width=55), fontsize=16, ha="center", va="top")
    fig.savefig(DATA_DIR / filename, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    header, data = load_data()
    n = len(data)

    # (col, filename, titel, subtitel, multi, group_ja_nee, plot_type, order)
    vragen = [
        (1, "V1_leeftijd", "V1: Leeftijd", "Wat is uw leeftijd?", False, False, "pie", None),
        (2, "V2_opleiding", "V2: Opleiding", "Wat is uw hoogst genoten opleiding?", False, False, "bar", None),
        (3, "V3_district", "V3: District", "In welk district bent u gevestigd?", False, False, "bar", None),
        (4, "V4_transport", "V4: Huidig transport", "Wat is uw huidige manier van transport?", False, False, "bar", None),
        (5, "V5_informatiebron", "V5: Informatiebron EV's", "Waar haalt u informatie over EV's vandaan? (Meerdere keuzes mogelijk)", True, False, "bar", None),
        (6, "V6_ev_types", "V6: Bekende EV-types", "Welke EV's zijn voor u bekend? (Meerdere keuze mogelijk)", True, False, "bar", None),
        (7, "V7_bekendheid_termen", "V7: Bekendheid BEV/HEV", "Hoe bekend bent u met de termen BEV en HEV? (1=niet bekend, 5=zeer bekend)", False, False, "bar", "v7likert"),
        (8, "V8a_batterij", "V8a: Batterij levensduur", "De batterijen hebben een korte levensduur en zijn gekoppeld aan hoge vervangingskosten.", False, False, "pie", ["Eens", "Oneens", "Ik weet het niet"]),
        (9, "V8b_schone_energie", "V8b: Schone energie", "Elektrische auto's leveren bijdrage aan schone energie.", False, False, "pie", ["Eens", "Oneens", "Ik weet het niet"]),
        (10, "V8c_afstand_range", "V8c: Afstand/range", "De afstand die een volgeladen EV kan afleggen, haalt het niet bij een benzineauto.", False, False, "pie", ["Eens", "Oneens", "Ik weet het niet"]),
        (11, "V8d_duurzaamheid_prijs", "V8d: Duurzaamheid/prijs", "De duurzaamheid van een EV op lange termijn weegt niet op tegen de prijs.", False, False, "pie", ["Eens", "Oneens", "Ik weet het niet"]),
        (12, "V9_wegen_geschikt", "V9: Wegen geschikt", "Zijn de wegen in Suriname geschikt voor het rijden van elektrische auto's naar uw mening?", False, True, "pie", ["Ja", "Nee", "Misschien/afhankelijk"]),
        (13, "V10_rijden_onder_water", "V10: Rijden onder water", "Denkt u dat u een elektrische auto kan rijden als de wegen onder water zijn?", False, True, "pie", ["Ja", "Nee", "Misschien/afhankelijk"]),
        (14, "V11_bereidheid_aanpassen", "V11: Bereidheid aan te passen", "In hoeverre bent u bereid uw transport aan te passen voor een duurzamer Suriname?", False, False, "bar", "v11likert"),
        (15, "V12_redenen_wel", "V12: Redenen wel EV", "Waarom zou u wel een elektrische auto willen aanschaffen? (Meerdere keuzes mogelijk)", True, False, "bar", None),
        (16, "V13_redenen_niet", "V13: Redenen geen EV", "Waarom zou u geen elektrische auto willen aanschaffen? (Meerdere keuzes mogelijk)", True, False, "bar", None),
        (17, "V14_type_ev", "V14: Type EV keuze", "Welke elektrische auto zou u willen aanschaffen?", False, False, "pie", None),
        (18, "V15_extra_betalen", "V15: Bereidheid extra betalen", "Hoeveel extra t.o.v. een benzineauto van dezelfde klasse zou u willen betalen?", False, False, "bar", ["Geen extra", "5-10% meer", "10-20% meer", ">20% meer"]),
        (19, "V16_budget", "V16: Budget EV", "Hoeveel bent u bereid te betalen voor een elektrische auto?", False, False, "bar", ["<$20.000", "$20-30k", "$30-50k", ">$50.000"]),
        (20, "V17_oplaad_toegankelijkheid", "V17: Oplaadtoegankelijkheid", "Welke toegankelijkheid tot het opladen van EV's zou u willen zien? (Meerdere keuzes mogelijk)", True, False, "bar", None),
        (21, "V18_stimulans", "V18: Stimuleringsmaatregelen", "Wat moet er in Suriname gedaan worden om EV's te stimuleren? (Meerdere keuzes mogelijk)", True, False, "bar", None),
    ]

    for col, fname, titel, subtitel, multi, ja_nee, ptype, order in vragen:
        counts, n_used = count_column(data, col, multi=multi, group_ja_nee=ja_nee)

        is_likert = order in ("v7likert", "v11likert")
        if order == "v7likert":
            counts = Counter({V7_LABEL.get(k, k): v for k, v in counts.items()})
            lbls = [V7_LABEL[k] for k in V7_ORDER]
        elif order == "v11likert":
            counts = Counter({V11_LABEL.get(k, k): v for k, v in counts.items()})
            lbls = [V11_LABEL[k] for k in V11_ORDER]
        else:
            lbls = order

        if ptype == "pie":
            plot_pie(counts, n_used, titel, subtitel, f"{fname}.png", order=lbls)
        else:
            top_n = 6 if multi else None
            plot_bar(counts, n_used, titel, subtitel, f"{fname}.png", order=lbls, top_n=top_n, small_labels=is_likert)

    print(f"n={n}")
    print(f"{len(vragen)} PNG's opgeslagen (alle vragen behalve V19)")


if __name__ == "__main__":
    main()
