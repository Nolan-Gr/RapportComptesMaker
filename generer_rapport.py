import csv
from collections import defaultdict
from datetime import datetime

########################## bloc que vous aurez à modif selon votre association ##########################

NOM_ASSO = "Association Nantaise pour l'Accès aux Ressources Numériques Collectives (AARNC)"
MENTION_LEGALE = "Association déclarée par application de la loi du 1er juillet 1901 et du décret du 16 août 1901"
EXERCICE = "2026"
SOLDE_INITIAL = 0.00
FICHIER_CSV = "operations.csv"
FICHIER_TEX = "rapport_comptes_aarnc.tex"

#########################################################################################################

MOIS_FR = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril",
    5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août",
    9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre",
}

def escape_latex(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

def fmt_eur(val: float) -> str:
    return f"{val:,.2f}".replace(",", " ").replace(".", ",") + r"\,\euro{}"

def lire_operations(path: str):
    ops = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            dt = datetime.strptime(row["date"].strip(), "%d-%m-%Y")
            ops.append({
                "date": dt,
                "mois": dt.month,
                "type": row["type"].strip().lower(),
                "categorie": row["categorie"].strip(),
                "libelle": row["libelle"].strip(),
                "montant": float(row["montant"].strip().replace(",", ".")),
                "moyen": row.get("moyen_paiement", "").strip(),
                "num_doc": row.get("num_doc", "").strip(),
            })
    ops.sort(key=lambda x: x["date"])
    return ops

def generer_latex(ops):
    ops_treso = [o for o in ops if o["type"] in ("recette", "depense")]

    total_rec = sum(o["montant"] for o in ops_treso if o["type"] == "recette")
    total_dep = sum(o["montant"] for o in ops_treso if o["type"] == "depense")
    resultat = total_rec - total_dep
    solde_final = SOLDE_INITIAL + resultat

    # agrégation par catégorie
    cat_rec = defaultdict(float)
    cat_dep = defaultdict(float)
    par_mois = defaultdict(list)

    for o in ops_treso:
        par_mois[o["mois"]].append(o)
        if o["type"] == "recette":
            cat_rec[o["categorie"]] += o["montant"]
        else:
            cat_dep[o["categorie"]] += o["montant"]

    lignes_cat = []
    for cat in sorted(set(cat_rec) | set(cat_dep)):
        r = cat_rec[cat]
        d = cat_dep[cat]
        lignes_cat.append(
            f"{escape_latex(cat)} & {fmt_eur(r)} & {fmt_eur(d)} & {fmt_eur(r - d)} \\\\"
        )
    bloc_cat = "\n".join(lignes_cat)

    # blocs mensuels
    blocs_mois = []
    for m in sorted(par_mois.keys()):
        ops_m = par_mois[m]
        rec_m = sum(o["montant"] for o in ops_m if o["type"] == "recette")
        dep_m = sum(o["montant"] for o in ops_m if o["type"] == "depense")

        lignes_m = []
        for o in ops_m:
            date_str = o["date"].strftime("%d/%m/%Y")
            rec_str = fmt_eur(o["montant"]) if o["type"] == "recette" else "--"
            dep_str = fmt_eur(o["montant"]) if o["type"] == "depense" else "--"
            lignes_m.append(
                f"{date_str} & \\seqsplit{{{escape_latex(o['num_doc'])}}} & "
                f"{escape_latex(o['categorie'])} & {escape_latex(o['libelle'])} & "
                f"{escape_latex(o['moyen'])} & {rec_str} & {dep_str} \\\\"
            )

        blocs_mois.append(rf"""
\subsection*{{{MOIS_FR[m]} {EXERCICE}}}
{{\small
\setlength{{\tabcolsep}}{{4pt}}
\renewcommand{{\arraystretch}}{{1.25}}
\begin{{xltabular}}{{\textwidth}}{{@{{}} l P{{1.5cm}} P{{2.6cm}} X P{{1.6cm}} R{{1.8cm}} R{{1.8cm}} @{{}}}}
\toprule
\textbf{{Date}} & \textbf{{N\textdegree\ doc.}} & \textbf{{Catégorie}} & \textbf{{Libellé}} & \textbf{{Paiement}} & \textbf{{Recette}} & \textbf{{Dépense}} \\
\midrule
\endhead
\bottomrule
\endfoot
{chr(10).join(lignes_m)}
\midrule
\multicolumn{{5}}{{r}}{{\textbf{{Total {MOIS_FR[m]}}}}} & \textbf{{{fmt_eur(rec_m)}}} & \textbf{{{fmt_eur(dep_m)}}} \\
\multicolumn{{5}}{{r}}{{\textbf{{Solde du mois}}}} & \multicolumn{{2}}{{r}}{{\textbf{{{fmt_eur(rec_m - dep_m)}}}}} \\
\end{{xltabular}}
}}
""")

    doc = rf"""\documentclass[a4paper,10pt]{{article}}
\usepackage{{mathpazo}}
\usepackage[french]{{babel}}
\usepackage[T1]{{fontenc}}
\usepackage[utf8]{{inputenc}}
\usepackage{{microtype}}
\usepackage[margin=1.5cm, portrait]{{geometry}}
\usepackage{{booktabs}}
\usepackage{{array}}
\usepackage{{xltabular}}
\usepackage{{eurosym}}
\usepackage{{seqsplit}}

% Colonnes à largeur fixe avec alignement propre
\newcolumntype{{P}}[1]{{>{{\raggedright\arraybackslash}}p{{#1}}}}
\newcolumntype{{R}}[1]{{>{{\raggedleft\arraybackslash}}p{{#1}}}}

\title{{\textbf{{{escape_latex(NOM_ASSO)}}}\\Rapport financier --- Exercice {EXERCICE}}}
\author{{{escape_latex(MENTION_LEGALE)}}}
\date{{}}

\begin{{document}}
\maketitle
\thispagestyle{{empty}}

\section*{{1. Synthèse de trésorerie}}
\renewcommand{{\arraystretch}}{{1.2}}
\begin{{tabular}}{{@{{}} l r @{{}}}}
\toprule
Solde initial & {fmt_eur(SOLDE_INITIAL)} \\
Total des recettes & {fmt_eur(total_rec)} \\
Total des dépenses & {fmt_eur(total_dep)} \\
\midrule
\textbf{{Résultat de l'exercice}} & \textbf{{{fmt_eur(resultat)}}} \\
\textbf{{Solde final}} & \textbf{{{fmt_eur(solde_final)}}} \\
\bottomrule
\end{{tabular}}

\section*{{2. Récapitulatif par catégorie}}
\begin{{tabular}}{{@{{}} l r r r @{{}}}}
\toprule
\textbf{{Catégorie}} & \textbf{{Recettes}} & \textbf{{Dépenses}} & \textbf{{Solde}} \\
\midrule
{bloc_cat}
\midrule
\textbf{{Total}} & \textbf{{{fmt_eur(total_rec)}}} & \textbf{{{fmt_eur(total_dep)}}} & \textbf{{{fmt_eur(resultat)}}} \\
\bottomrule
\end{{tabular}}

\newpage
\section*{{3. Détail des opérations par mois}}
{"".join(blocs_mois)}

\vspace{{1.5cm}}
\begin{{tabular}}{{@{{}} p{{8cm}} p{{8cm}} @{{}}}}
\textbf{{Le Trésorier}} & \textbf{{Le(s) Président(s)}} \\[1.2cm]
\rule{{5cm}}{{0.4pt}} & \rule{{5cm}}{{0.4pt}}
\end{{tabular}}

\end{{document}}
"""
    with open(FICHIER_TEX, "w", encoding="utf-8") as f:
        f.write(doc)

if __name__ == "__main__":
    operations = lire_operations(FICHIER_CSV)
    generer_latex(operations)
    print(f"Généré : {FICHIER_TEX} ({len(operations)} opérations)")