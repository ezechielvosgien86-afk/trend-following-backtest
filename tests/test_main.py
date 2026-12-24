"""Le programme entier doit marcher du début à la fin, ici sur des données inventées."""

import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

import market
import metrics
import robustness
import strategy

# Tout ce que le programme affiche sur le marché inventé plus bas. Les nombres ont été calculés à part, sans ce code
# « … » : cette date n'est pas vérifiée, car plusieurs ventes sont à égalité
EXPECTED = """
Étape 1 : récupérer les rendements du marché américain, et suivre 1 $ placé.
Marché américain du 01/07/1926 au 31/12/2025
Jours de bourse : 25960
Jours de hausse : 62%
Rendement moyen/jour : +0.02%
Meilleur jour : +20.1% (17/03/2020)
Pire jour : -15.0% (16/03/2020)
1 $ placé au départ : 475 $ à la fin
Graphique enregistré : figures/etape_1_marche.png
Étapes 2 et 3 : la règle de tendance, puis ce qu'elle rapporte chaque jour, frais compris.
Règle appliquée du 07/04/1927 au 31/12/2025
Jours investis : 62%
Entrées et sorties : 113
Graphique enregistré : figures/etape_2_regle.png
Acheter et garder : 1 $ devient 389 $
Règle des 200 jours : 1 $ devient 22 112 $
La même, sans frais : 1 $ devient 24 757 $
Graphique enregistré : figures/etape_3_comparaison.png
Étape 4 : mesurer le gain, le risque et la pire chute, puis la part du hasard.
Gain par an Risque Sharpe Pire chute 1 $ devient
Acheter et garder 6.23% 3.25% 1.07 -16.4% 389 $
Règle des 200 jours 10.66% 2.28% 3.31 -15.1% 22 112 $
Mélange fixe, 62% d'actions 4.86% 2.01% 1.07 -9.9% 108 $
Écart de gain par an : +4.44 point pour la règle
Marge d'erreur : ± 0.37, donc un écart entre +4.06 et +4.81
Face au mélange fixe : +5.81 points, marge d'erreur ± 0.27
Graphique enregistré : figures/etape_4_chutes.png
Étape 5 : changer un réglage à la fois, puis regarder chaque vente, pour voir si le résultat tient.
Règle et Garder : gains par an. Écart et Marge : en points de gain par an.
Durée de la moyenne
Règle Garder Écart Marge Chute règle Chute garder
50 jours 16.03% 6.32% +9.71 ± 0.37 -15% -16%
100 jours 14.25% 6.32% +7.93 ± 0.37 -15% -16%
150 jours 12.43% 6.32% +6.11 ± 0.38 -15% -16%
200 jours 10.75% 6.32% +4.43 ± 0.38 -15% -16%
250 jours 9.03% 6.32% +2.71 ± 0.38 -15% -16%
300 jours 7.47% 6.32% +1.15 ± 0.38 -15% -16%
Période
Règle Garder Écart Marge Chute règle Chute garder
1927-1949 7.63% 2.22% +5.42 ± 0.37 -6% -16%
1950-1969 7.93% 2.58% +5.36 ± 0.40 -6% -16%
1970-1989 7.93% 2.57% +5.36 ± 0.40 -6% -16%
1990-2009 7.94% 2.58% +5.36 ± 0.40 -6% -16%
2010-2025 26.41% 27.90% -1.49 ± 2.08 -15% -15%
1933-2025 10.92% 6.57% +4.36 ± 0.40 -15% -16%
1993-2025 16.58% 14.22% +2.35 ± 1.03 -15% -16%
Frais par achat ou vente
Règle Garder Écart Marge Chute règle Chute garder
Sans frais 10.79% 6.23% +4.56 ± 0.37 -15% -16%
0,10 % 10.66% 6.23% +4.44 ± 0.37 -15% -16%
0,25 % 10.47% 6.23% +4.25 ± 0.38 -15% -16%
0,50 % 10.16% 6.22% +3.93 ± 0.39 -16% -16%
Moment de l'achat
Règle Garder Écart Marge Chute règle Chute garder
Le soir même 10.66% 6.23% +4.44 ± 0.37 -15% -16%
Le lendemain soir 10.75% 6.23% +4.52 ± 0.17 -15% -16%
Ventes de la règle, et ce que le prix a fait jusqu'au rachat
Ventes Rachats plus chers Surcoût moyen Meilleure vente Date
1927-2025 56 2 +10.1% -6% …
1927-1949 15 0 NaN -6% …
1950-1969 13 0 NaN -6% …
1970-1989 13 0 NaN -6% …
1990-2009 13 0 NaN -6% …
2010-2025 2 2 +10.1% +0% 06/2018
1933-2025 52 2 +10.1% -6% …
1993-2025 13 2 +10.1% -6% …
Graphique enregistré : figures/etape_5_essais.png
"""


def invented_market():
    """Un marché inventé, de 1926 à 2025 comme le vrai : 220 jours de hausse, 180 jours de baisse, et on recommence.

    Un jour sur cent, il ne bouge pas. À partir de 2010, il monte toujours, sauf quatre fois :
    - en 2015, il passe sous sa moyenne de 199 jours, mais pas sous celle de 200 : la règle ne doit pas vendre ;
    - en 2018, il passe sous sa moyenne de 200 jours, mais pas sous celle de 201 : la règle doit vendre ;
    - en 2020, un krach est effacé le lendemain : la règle rachète plus cher ;
    - le dernier jour, il baisse un peu : il ne finit donc pas à son plus haut.
    """
    days = pd.bdate_range("1926-07-01", "2025-12-31", name="date")
    returns = pd.Series([0.001 if day % 400 < 220 else -0.001 for day in range(len(days))], index=days)
    returns["2010":] = 0.001
    returns.iloc[::100] = 0.0
    returns["2015-06-15"], returns["2018-06-15"] = -0.0912, -0.0924
    returns["2020-03-16"], returns["2020-03-17"] = -0.15, 0.201
    returns.iloc[-1] = -0.015
    return pd.DataFrame({"market": returns, "cash": 0.0001})


def test_the_whole_program_runs(tmp_path):
    for file in Path(__file__).parent.parent.glob("*.py"):
        shutil.copy(file, tmp_path)
    (tmp_path / "data").mkdir()
    invented_market().to_csv(tmp_path / "data" / "market.csv")

    command = [sys.executable, "-X", "utf8", "main.py"]  # utf8 : les accents passent aussi sous Windows
    result = subprocess.run(command, cwd=tmp_path, capture_output=True, encoding="utf-8")
    assert result.returncode == 0, result.stderr
    # On compare ligne par ligne, sans les espaces qui alignent les colonnes : rien en plus, rien en moins
    printed = [" ".join(line.split()) for line in result.stdout.splitlines() if line.strip()]
    expected = EXPECTED.strip().splitlines()
    assert len(printed) == len(expected)
    for line, wanted in zip(printed, expected):
        assert line == wanted or (wanted.endswith(" …") and line.startswith(wanted[:-1]))

    images = sorted(file.name for file in (tmp_path / "figures").iterdir())
    assert images == [
        "etape_1_marche.png",
        "etape_2_regle.png",
        "etape_3_comparaison.png",
        "etape_4_chutes.png",
        "etape_5_essais.png",
    ]


def test_the_images_show_the_same_numbers_as_the_text(monkeypatch):
    drawn = {}  # pour chaque image, ce que l'étape lui donne à dessiner
    for step in [market, strategy, metrics, robustness]:
        monkeypatch.setattr(step, "load_market", invented_market)
        for name in [key for key in vars(step) if key.startswith("plot_")]:
            monkeypatch.setattr(step, name, lambda *given: drawn.update({given[-1].name: given}))
        step.main()

    assert {name: given[-2] for name, given in drawn.items()} == {  # les titres
        "etape_1_marche.png": "1 $ placé sur le marché américain en 1926",
        "etape_2_regle.png": "La règle pendant la crise de 2008, et après",
        "etape_3_comparaison.png": "1 $ placé en 1927, frais compris",
        "etape_4_chutes.png": "Les chutes depuis le dernier sommet, frais compris",
        "etape_5_essais.png": "Gain par an : la règle contre acheter et garder, essai par essai",
    }
    # Les 19 essais, réglage par réglage
    tables = drawn.pop("etape_5_essais.png")[0]
    assert [len(table) for table in tables.values()] == [6, 7, 4, 2]
    for table in tables.values():
        for name, trial in table.iterrows():  # chaque point de l'image est une ligne affichée
            gains = f"{trial['Règle']:.2%} {trial['Garder']:.2%} {trial['Écart']:+.2f} ± {trial['Marge']:.2f}"
            assert f"\n{name} {gains} " in EXPECTED
    # Les autres images : la première et la dernière année de chacune, sans sauter un seul jour de bourse
    assert {name: (given[0].index[0].year, given[0].index[-1].year) for name, given in drawn.items()} == {
        "etape_1_marche.png": (1926, 2025),
        "etape_2_regle.png": (2007, 2012),
        "etape_3_comparaison.png": (1927, 2025),
        "etape_4_chutes.png": (1927, 2025),
    }
    days = invented_market().index
    for given in drawn.values():
        assert given[0].index.equals(days[days.slice_indexer(given[0].index[0], given[0].index[-1])])
    # Les montants à la fin des courbes, puis les pires chutes, avec le nom de chaque placement
    ends = {name: drawn[name][0].iloc[-1].to_dict() for name in ["etape_1_marche.png", "etape_3_comparaison.png"]}
    assert ends["etape_1_marche.png"] == pytest.approx({"Marché américain": 475}, abs=0.5)
    assert ends["etape_3_comparaison.png"] == pytest.approx(
        {"Acheter et garder": 389, "Règle des 200 jours": 22112}, abs=0.5
    )
    falls = drawn["etape_4_chutes.png"][0]
    worst = {"Acheter et garder": -0.164, "Règle des 200 jours": -0.151}
    assert falls.min().to_dict() == pytest.approx(worst, abs=0.0005)
    assert falls.iloc[-1].tolist() == pytest.approx([-0.015, -0.015])  # la baisse du dernier jour
    # Acheter et garder vient toujours en premier : il a donc la même couleur dans les deux images
    assert list(ends["etape_3_comparaison.png"]) == list(falls) == ["Acheter et garder", "Règle des 200 jours"]
    # La moyenne porte bien sur 200 jours, et le fond gris suit la décision de la veille au soir
    prices, average, position = drawn["etape_2_regle.png"][:3]
    assert average.iloc[-1] == pytest.approx(prices.iloc[-200:].mean())
    assert position.iloc[1:].tolist() == (prices > average).iloc[:-1].tolist()
