"""Étape 1 : récupérer les rendements du marché américain, et suivre 1 $ placé."""

from pathlib import Path

import pandas as pd

from charts import dollars, plot_growth

# Bibliothèque de données de Kenneth French, professeur à Dartmouth
URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip"

# Date fixe, pour que tout le monde retrouve presque les mêmes chiffres (la source corrige parfois le passé).
# Si tu la changes, garde la même forme (2026-06-30, zéros compris), et choisis un jour de bourse déjà publié. Supprime
# data/market.csv, pour le télécharger de nouveau, et adapte robustness.py et les tests, qui s'arrêtent en 2025.
LAST_DAY = "2025-12-31"

FOLDER = Path(__file__).parent
DATA_FILE = FOLDER / "data" / "market.csv"


def download_market():
    """Télécharge les rendements de chaque jour (0.01 = +1 %), dans deux colonnes :

    market : les actions américaines cotées en bourse, dividendes compris
    cash   : l'argent laissé de côté, placé en bons du Trésor américain
    """
    try:
        table = pd.read_csv(URL, skiprows=4, index_col=0)  # le fichier commence par 3 lignes de texte et une ligne vide
    except Exception as error:  # quelle que soit la panne : pas de connexion, coupure, réponse illisible
        raise RuntimeError(f"Données non reçues ({error}). Vérifie ta connexion internet, puis relance.") from None

    table = table.dropna()  # retire la dernière ligne, une mention de copyright sans chiffres
    table.index = pd.to_datetime(table.index, format="%Y%m%d").rename("date")

    # Le fichier est en pourcentages, et donne le marché « moins les liquidités » : on les rajoute
    returns = pd.DataFrame({"market": table["Mkt-RF"] + table["RF"], "cash": table["RF"]}) / 100
    return returns.loc[:LAST_DAY]


def load_market():
    """Renvoie les rendements. Ils sont téléchargés une seule fois, puis relus dans data/market.csv."""
    if not DATA_FILE.exists():
        returns = download_market()
        DATA_FILE.parent.mkdir(exist_ok=True)
        unfinished = DATA_FILE.with_suffix(".part")
        returns.to_csv(unfinished)
        unfinished.rename(DATA_FILE)  # le fichier prend son vrai nom une fois complet

    # Un fichier coupé plus tard donnerait des résultats faux, sans prévenir : on vérifie son début et sa fin
    text = DATA_FILE.read_text(encoding="utf-8", errors="replace")
    if not (text.startswith("date,market,cash") and text.endswith("\n") and text.splitlines()[-1].startswith(LAST_DAY)):
        raise RuntimeError(
            f"Le fichier data/{DATA_FILE.name} est incomplet ou abîmé : il doit finir au {LAST_DAY}. "
            "Supprime-le, puis relance : il sera téléchargé de nouveau. "
            "Si ce message revient, la source n'a pas ce jour : change LAST_DAY dans market.py."
        )
    return pd.read_csv(DATA_FILE, index_col="date", parse_dates=True)


def growth_of_one(returns):
    """Valeur, jour après jour, de 1 $ placé au départ : un jour à +1 % multiplie la valeur de la veille par 1,01."""
    return (1 + returns).cumprod()


def main():
    returns = load_market()["market"]
    growth = growth_of_one(returns)

    print(f"Marché américain du {returns.index[0]:%d/%m/%Y} au {returns.index[-1]:%d/%m/%Y}")
    print(f"Jours de bourse       : {len(returns)}")
    print(f"Jours de hausse       : {(returns > 0).mean():.0%}")
    print(f"Rendement moyen/jour  : {returns.mean():+.2%}")
    print(f"Meilleur jour         : {returns.max():+.1%} ({returns.idxmax():%d/%m/%Y})")
    print(f"Pire jour             : {returns.min():+.1%} ({returns.idxmin():%d/%m/%Y})")
    print(f"1 $ placé au départ   : {dollars(growth.iloc[-1])} à la fin")

    chart = FOLDER / "figures" / "etape_1_marche.png"
    plot_growth(growth.to_frame("Marché américain"), "1 $ placé sur le marché américain en 1926", chart)
    print(f"Graphique enregistré  : figures/{chart.name}")


if __name__ == "__main__":
    main()
