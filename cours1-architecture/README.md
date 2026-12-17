# Cours 1 – Analyse architecturale d'un système d'information universitaire

Compte rendu 1 – Master Systèmes d'Information, Université de Nouakchott.

Ce travail est un **rapport** (pas de code à exécuter).

| Fichier | Contenu |
|---|---|
| `rapport.md` | Compte rendu (source, lisible directement sur GitHub) |
| `Compte-rendu-1.pdf` | Version PDF mise en page avec LaTeX (page de garde, sommaire, numérotation) |
| `Compte-rendu-1.tex` | Source LaTeX autonome (à compiler avec XeLaTeX ou à importer sur Overleaf avec le dossier `schemas/`) |
| `Compte-rendu-1.docx` | Version Word modifiable |
| `schemas/*.mmd` | Sources Mermaid des schémas |
| `schemas/*.png` | Schémas exportés (architecture, flux de consultation des notes) |

Le rapport suit les 8 points demandés : système et domaine, acteurs, schéma d'architecture, parcours utilisateur, IoC et DRY, ressources REST, conclusion, références.

Les exemples de ressources REST, d'IoC et de DRY s'appuient sur le code réel du TP 4 (`../cours4-fastapi/`).

## Régénérer les schémas et les documents

```bash
npm install -g @mermaid-js/mermaid-cli
mmdc -i schemas/architecture.mmd -o schemas/architecture.png -s 2 -b white
mmdc -i schemas/flux-consultation-notes.mmd -o schemas/flux-consultation-notes.png -s 2 -b white
pandoc rapport.md -o Compte-rendu-1.docx --resource-path=.
# PDF et .tex LaTeX (nécessite pandoc et XeLaTeX), depuis la racine du dépôt :
python latex/build.py 1
```
