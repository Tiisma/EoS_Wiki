"""Construit les données de la chaîne des ateliers à partir des fiches métiers publiées.

Usage : python -I tools/chaine.py <dossier des fiches métiers> <fichier .js de sortie> [fr|en]
Exemple : python -I tools/chaine.py ../sombreterre-vintagestory/lore-and-roleplay/informations-roleplay/metiers site/fr/chaine-data.js fr

Source : la section « Ce qu'il achète et ce qu'il vend » (« What they buy and what they sell ») de chaque fiche.
- Tableau « Il achète | Pour | Auprès de » : un lien vendeur -> acheteur par vendeur cité.
- Tableau « Il vend | À » : complète les liens que l'acheteur n'a pas notés dans sa propre fiche.
Seuls les onze métiers sont gardés (« Tous », « Gardes », « voyageurs »… sont ignorés).
Les liens Markdown des cellules sont réduits à leur texte.
Le fichier produit est un script (window.CHAINE) pour que la page marche aussi ouverte en local.
"""
import json
import re
import sys
from pathlib import Path

# (fichier de la fiche, nom affiché, identifiant = nom du sceau). Même ordre dans les deux langues.
LANGS = {
    "fr": {
        "section": r"^## Ce qu.il ach",
        "achat": "Il achète",
        "vente": "Il vend",
        "et": " et ",
        "articles": r"^(le |la |les |l'|l’)",
        "metiers": [
            ("paysan", "Paysan", "paysan"),
            ("eleveur", "Éleveur", "eleveur"),
            ("boisier", "Boisier", "boisier"),
            ("batisseur", "Bâtisseur", "batisseur"),
            ("mineur", "Mineur", "mineur"),
            ("forgeron", "Forgeron", "forgeron"),
            ("arts-du-feu", "Arts du feu", "arts-du-feu"),
            ("drapier", "Drapier", "drapier"),
            ("tavernier", "Tavernier", "tavernier"),
            ("apothicaire", "Apothicaire", "apothicaire"),
            ("lettre-marchand", "Lettré", "lettre"),
        ],
        "alias": {"marchand": "lettre", "marchands": "lettre", "lettré": "lettre"},
    },
    "en": {
        "section": r"^## What they buy",
        "achat": "They buy",
        "vente": "They sell",
        "et": " and ",
        "articles": r"^(the )",
        "metiers": [
            ("farmer", "Farmer", "paysan"),
            ("herder", "Herder", "eleveur"),
            ("woodworker", "Woodworker", "boisier"),
            ("builder", "Builder", "batisseur"),
            ("miner", "Miner", "mineur"),
            ("blacksmith", "Blacksmith", "forgeron"),
            ("fire-arts", "Fire arts", "arts-du-feu"),
            ("draper", "Draper", "drapier"),
            ("tavern-keeper", "Tavernkeeper", "tavernier"),
            ("apothecary", "Apothecary", "apothicaire"),
            ("scholar-merchant", "Scholar", "lettre"),
        ],
        "alias": {"merchant": "lettre", "merchants": "lettre", "tavern keeper": "tavernier"},
    },
}


def cellules(ligne):
    """Cellules d'une ligne de tableau, sans les liens Markdown (on garde leur texte)."""
    ligne = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", ligne)
    return [c.strip() for c in ligne.strip().strip("|").split("|")]


def tableaux(md, cfg):
    """Renvoie (lignes achat, lignes vente) de la section achats/ventes."""
    m = re.search(cfg["section"] + r".*?$(.*?)(?=^## |\Z)", md, re.S | re.M)
    if not m:
        return [], []
    achats, ventes, courant = [], [], None
    for ligne in m.group(1).splitlines():
        if not ligne.startswith("|"):
            continue
        c = cellules(ligne)
        if c[0].startswith(cfg["achat"]):
            courant = achats
            continue
        if c[0].startswith(cfg["vente"]):
            courant = ventes
            continue
        if set(c[0]) <= set("-: ") or courant is None:
            continue
        courant.append(c)
    return achats, ventes


def main():
    src, dest = Path(sys.argv[1]), Path(sys.argv[2])
    cfg = LANGS[sys.argv[3] if len(sys.argv) > 3 else "fr"]
    alias = {nom.lower(): sceau for _, nom, sceau in cfg["metiers"]}
    alias.update(cfg["alias"])

    def ids(texte):
        out = []
        for part in re.split(r"," + "|" + cfg["et"], texte):
            k = alias.get(re.sub(cfg["articles"], "", part.strip().lower()))
            if k and k not in out:
                out.append(k)
        return out

    liens = {}  # (vendeur, acheteur) -> {"achat": [...], "vente": [...]}
    for fichier, _, moi in cfg["metiers"]:
        achats, ventes = tableaux((src / f"{fichier}.md").read_text(encoding="utf-8"), cfg)
        for objet, pour, aupres in (r[:3] for r in achats if len(r) >= 3):
            for v in ids(aupres):
                if v != moi:
                    liens.setdefault((v, moi), {"achat": [], "vente": []})["achat"].append({"objet": objet, "pour": pour})
        for objet, a in (r[:2] for r in ventes if len(r) >= 2):
            for ach in ids(a):
                if ach != moi:
                    liens.setdefault((moi, ach), {"achat": [], "vente": []})["vente"].append({"objet": objet})
    data = {
        "metiers": [{"id": s, "nom": n, "fiche": f} for f, n, s in cfg["metiers"]],
        "liens": [],
    }
    for (v, a), d in sorted(liens.items()):
        # La fiche de l'acheteur fait foi ; la fiche du vendeur sert seulement s'il n'a rien noté.
        objets = [[x["objet"], x["pour"]] for x in d["achat"]] or [[x["objet"], ""] for x in d["vente"]]
        data["liens"].append({"de": v, "vers": a, "objets": objets})
    dest.write_text("/* Généré par tools/chaine.py à partir des fiches métiers publiées. Ne pas modifier à la main. */\n"
                    "window.CHAINE = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
                    encoding="utf-8", newline="\n")
    print(len(data["liens"]), "liens entre", len(data["metiers"]), "métiers ->", dest)


if __name__ == "__main__":
    main()
