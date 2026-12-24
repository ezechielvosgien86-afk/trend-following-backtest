"""Étape 4 : mesurer le gain, le risque et la pire chute, puis la part du hasard."""

import pandas as pd

from charts import dollars, plot_drawdowns
from market import FOLDER, growth_of_one, load_market
from strategy import compare


def years(returns):
    """Nombre d'années entre le premier et le dernier jour."""
    return (returns.index[-1] - returns.index[0]).days / 365.25


def days_per_year(returns):
    """Nombre de jours de bourse par an. On le compte, car il change : jusqu'en 1952, la bourse ouvrait le samedi."""
    return len(returns) / years(returns)


def annual_return(returns):
    """Gain par an : le taux qui, répété chaque année, mène au montant final."""
    return growth_of_one(returns).iloc[-1] ** (1 / years(returns)) - 1


def annual_volatility(returns):
    """Risque : l'ampleur habituelle des hausses et des baisses sur un an (la volatilité, dans le métier).

    std (l'écart-type) la donne pour un seul jour. Sur 100 jours, hausses et baisses se compensent en partie :
    l'ampleur n'est pas 100 fois plus grande, mais 10 fois, la racine carrée de 100.
    """
    return returns.std() * days_per_year(returns) ** 0.5


def sharpe_ratio(returns, cash):
    """Ce qu'on gagne de plus que les liquidités, divisé par le risque. Plus c'est haut, mieux le risque est payé."""
    extra = returns - cash.loc[returns.index]
    return extra.mean() / extra.std() * days_per_year(returns) ** 0.5


def drawdowns(returns):
    """Chute de chaque jour depuis le dernier sommet : 0 au sommet, -0.5 quand la moitié est perdue."""
    growth = growth_of_one(returns)
    peak = growth.cummax().clip(lower=1)  # le 1 $ de départ compte comme un sommet
    return growth / peak - 1


def gap_error(returns, other_returns):
    """Marge d'erreur sur l'écart de gain par an entre deux placements : l'écart que le hasard suffit à créer.

    1.645 est le nombre habituel pour une marge à 90 % : 9 fois sur 10, le hasard crée un écart plus petit que ça.
    Le calcul est simplifié : en tirant les jours au sort, on trouve sur le siècle une marge environ 10 % plus grande.
    """
    gap = returns - other_returns
    return 1.645 * annual_volatility(gap) / years(gap) ** 0.5


def measures(returns, cash):
    """Les mesures d'un placement, prêtes à être affichées."""
    return {
        "Gain par an": f"{annual_return(returns):.2%}",
        "Risque": f"{annual_volatility(returns):.2%}",
        "Sharpe": f"{sharpe_ratio(returns, cash):.2f}",
        "Pire chute": f"{drawdowns(returns).min():.1%}",
        "1 $ devient": dollars(growth_of_one(returns).iloc[-1]),
    }


def main():
    returns = load_market()
    placements = compare(returns)
    table = pd.DataFrame({name: measures(placements[name], returns["cash"]) for name in placements})
    print(table.T.to_string())  # .T échange lignes et colonnes : une ligne par placement

    hold, rule, mix = [placements[name] for name in placements]
    gap = 100 * (annual_return(rule) - annual_return(hold))
    error = 100 * gap_error(rule, hold)
    print(f"Écart de gain par an  : {gap:+.2f} point pour la règle")
    print(f"Marge d'erreur        : ± {error:.2f}, donc un écart entre {gap - error:+.2f} et {gap + error:+.2f}")
    gap = 100 * (annual_return(rule) - annual_return(mix))
    print(f"Face au mélange fixe  : {gap:+.2f} points, marge d'erreur ± {100 * gap_error(rule, mix):.2f}")

    chart = FOLDER / "figures" / "etape_4_chutes.png"
    falls = drawdowns(placements[["Acheter et garder", "Règle des 200 jours"]])
    plot_drawdowns(falls, "Les chutes depuis le dernier sommet, frais compris", chart)
    print(f"Graphique enregistré  : figures/{chart.name}")


if __name__ == "__main__":
    main()
