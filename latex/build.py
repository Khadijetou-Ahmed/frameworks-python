#!/usr/bin/env python3
"""Construit le compte rendu en LaTeX (.tex) et PDF depuis rapport.md.

Usage : python latex/build.py N   avec N = 1, 2, 3 ou 4 (numéro du TP)
Prérequis : pandoc et XeLaTeX. Sans LaTeX local, envoyer le .tex et les images sur Overleaf.
"""
import re, subprocess, sys, tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
TPS = {
    "1": dict(dossier="cours1-architecture", numero="1",
              titre="Analyse architecturale d'un système d'information universitaire",
              sous_titre="Cours 1 : Introduction et architectures logicielles"),
    "2": dict(dossier="cours2-django", numero="2",
              titre="Conception d'une application web full-stack avec Django",
              sous_titre="Cours 2 : Philosophie, MVT, ORM, Middleware et Admin"),
    "3": dict(dossier="cours3-flask", numero="3",
              titre="Gestion des salles de cours avec Flask et Flask-RESTful",
              sous_titre="Cours 3 : Flask et les microframeworks web"),
    "4": dict(dossier="cours4-fastapi", numero="4",
              titre="API de gestion des notes avec FastAPI",
              sous_titre="Cours 4 : FastAPI et les API modernes"),
}

def page_garde(tp):
    return rf"""\begin{{titlepage}}
\thispagestyle{{empty}}
\centering
{{\large\bfseries Université de Nouakchott\par}}
{{\large Faculté des Sciences et Techniques\par}}
{{\large Département d'Informatique\par}}
\vspace{{0.6cm}}
{{\large Master Systèmes d'Information\par}}
{{Année universitaire 2026-2027\par}}
\vspace{{2cm}}
\rule{{\linewidth}}{{0.8pt}}\par\vspace{{0.5cm}}
{{\Large\bfseries Introduction aux frameworks Python\par}}
\vspace{{0.4cm}}
{{\huge\bfseries Compte rendu {tp['numero']}\par}}
\vspace{{0.6cm}}
{{\LARGE {tp['titre']}\par}}
\vspace{{0.4cm}}
{{\large\itshape {tp['sous_titre']}\par}}
\vspace{{0.5cm}}\rule{{\linewidth}}{{0.8pt}}\par
\vfill
\begin{{tabular}}{{rl}}
\textbf{{Réalisé par :}} & \etudiant \\[0.4cm]
\textbf{{Matricule :}} & \matricule \\[0.4cm]
\textbf{{Enseignant :}} & Dr Cheikh Ahmed Telmoud \\[0.4cm]
\textbf{{Date :}} & Décembre 2026 \\
\end{{tabular}}
\vspace{{1.5cm}}
\end{{titlepage}}
\pagenumbering{{roman}}
"""

DEBUT_CORPS = r"""\newpage
\pagenumbering{arabic}
"""

def preparer(md):
    md = re.sub(r"\A---.*?\n---\n", "", md, flags=re.S)              # métadonnées YAML
    md = re.sub(r"\*\*Master Systèmes.*?Enseignant : [^\n]*\n", "", md, flags=re.S)  # redondant avec la page de garde
    md = re.sub(r"(?m)^(#+) \d+(\.\d+)*\.? ", r"\1 ", md)           # numérotation automatique par LaTeX
    md = re.sub(r"(?m)^# (Résumé|Introduction)$", r"# \1 {-}", md)
    md = md.replace("# Résumé {-}", "```{=latex}\n" + DEBUT_CORPS + "```\n\n# Résumé {-}", 1)
    return md

def main():
    tp = TPS[sys.argv[1]]
    dossier = RACINE / tp["dossier"]
    md = preparer((dossier / "rapport.md").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        src, garde = Path(tmp, "src.md"), Path(tmp, "garde.tex")
        src.write_text(md, encoding="utf-8"); garde.write_text(page_garde(tp), encoding="utf-8")
        base = ["pandoc", str(src), "--resource-path", str(dossier), "-N", "--toc", "--toc-depth=2",
                "-V", "documentclass=article", "-V", "fontsize=11pt", "-V", "geometry:a4paper,margin=2.5cm",
                "-V", "lang=fr", "-V", "colorlinks=true", "-V", "urlcolor=blue", "-V", "linkcolor=black",
                "-V", "mainfont=TeX Gyre Termes", "-V", "monofont=DejaVu Sans Mono", "-V", "monofontoptions=Scale=0.85",
                "-V", f"title-meta={tp['titre']}", "-V", "author-meta=Université de Nouakchott", "--highlight-style=tango",
                "-H", str(RACINE / "latex" / "preamble.tex"), "-B", str(garde), "-s", "--pdf-engine=xelatex"]
        nom = f"Compte-rendu-{tp['numero']}"
        subprocess.run(base + ["-o", str(dossier / f"{nom}.pdf")], check=True, cwd=dossier)
        # source .tex autonome (pour Overleaf)
        tex = [a for a in base if a != "--pdf-engine=xelatex"]
        subprocess.run(tex + ["-o", str(dossier / f"{nom}.tex")], check=True, cwd=dossier)
    print("OK :", dossier / f"{nom}.pdf")

main()
