"""Étapes 2 et 3 : la règle de tendance, puis ce qu'elle rapporte chaque jour, frais compris."""

import pandas as pd

from charts import dollars, plot_growth, plot_trend
from market import FOLDER, growth_of_one, load_market


def moving_average(prices, days=200):
    """Moyenne des `days` derniers prix, celui du jour compris. Elle commence quand il y a assez de jours."""
    return prices.rolling(days).mean().dropna()


def signal(prices, days=200):
    """Décision de chaque soir : 1 si le prix dépasse sa moyenne (investi), 0 sinon (en liquidités)."""
    average = moving_average(prices, days)
    return (prices.loc[average.index] > average).astype(int)


def positions(decisions):
    """Position de chaque jour : la décision de la veille au soir, jamais celle du jour même."""
    return decisions.shift(1).dropna().astype(int)


def trades(position):
    """Les jours où l'on achète ou vend. Avant le premier jour, on n'a rien : commencer investi est donc un achat."""
    return position != position.shift(fill_value=0)


def strategy_returns(position, returns, cost=0.001):
    """Rendement de chaque jour : le marché si on est investi, les liquidités sinon, moins les frais.

    cost : ce que coûte chaque achat ou vente (0.001 = 0,10 % du portefeuille)
    """
    returns = returns.loc[position.index]  # le marché commence avant la règle : on garde les jours de la règle
    # trades répond True ou False, que Python compte comme 1 ou 0 : sans achat ni vente, pas de frais
    return position * returns["market"] + (1 - position) * returns["cash"] - cost * trades(position)


def compare(returns, days=200):
    """Trois façons de placer 1 $ à partir du même jour, frais compris. Chaque colonne donne les rendements de l'une.

    Le mélange fixe a toujours la même part d'actions, celle que la règle a en moyenne. Il montre ce qu'on
    obtient en prenant simplement moins d'actions, sans suivre de tendance.
    """
    position = positions(signal(growth_of_one(returns["market"]), days))
    always_invested = pd.Series(1, index=position.index)
    share = position.mean()
    return pd.DataFrame(
        {
            "Acheter et garder": strategy_returns(always_invested, returns),
            f"Règle des {days} jours": strategy_returns(position, returns),
            # Le mélange ne paie de frais que sur la part d'actions achetée au départ. Pour garder cette part, il
            # achète ou vend ensuite un peu chaque jour : environ 0,04 point de frais par an, qu'on néglige.
            f"Mélange fixe, {share:.0%} d'actions": strategy_returns(share * always_invested, returns, 0.001 * share),
        }
    )


def main():
    returns = load_market()
    prices = growth_of_one(returns["market"])
    average = moving_average(prices)
    position = positions(signal(prices))

    print(f"Règle appliquée du {position.index[0]:%d/%m/%Y} au {position.index[-1]:%d/%m/%Y}")
    print(f"Jours investis        : {position.mean():.0%}")
    print(f"Entrées et sorties    : {trades(position).sum()}")

    chart = FOLDER / "figures" / "etape_2_regle.png"
    first, last = "2007", "2012"  # une période où la règle aide (2008), puis se trompe souvent (2010 et 2011)
    plot_trend(
        prices.loc[first:last],
        average.loc[first:last],
        position.loc[first:last],
        "La règle pendant la crise de 2008, et après",
        chart,
    )
    print(f"Graphique enregistré  : figures/{chart.name}")

    # 1 $ placé le même jour de deux façons : acheter une fois et garder, ou suivre la règle
    curves = growth_of_one(compare(returns)[["Acheter et garder", "Règle des 200 jours"]])
    rule_without_costs = growth_of_one(strategy_returns(position, returns, cost=0))

    print(f"Acheter et garder     : 1 $ devient {dollars(curves['Acheter et garder'].iloc[-1])}")
    print(f"Règle des 200 jours   : 1 $ devient {dollars(curves['Règle des 200 jours'].iloc[-1])}")
    print(f"La même, sans frais   : 1 $ devient {dollars(rule_without_costs.iloc[-1])}")

    chart = FOLDER / "figures" / "etape_3_comparaison.png"
    plot_growth(curves, f"1 $ placé en {position.index[0]:%Y}, frais compris", chart)
    print(f"Graphique enregistré  : figures/{chart.name}")


if __name__ == "__main__":
    main()
