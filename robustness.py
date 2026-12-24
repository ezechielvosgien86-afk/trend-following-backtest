"""Étape 5 : changer un réglage à la fois, puis regarder chaque vente, pour voir si le résultat tient."""

import pandas as pd

from charts import plot_trials
from market import FOLDER, growth_of_one, load_market
from metrics import annual_return, drawdowns, gap_error
from strategy import positions, signal, strategy_returns, trades

LENGTHS = [50, 100, 150, 200, 250, 300]
PERIODS = [
    ("1927", "1949"),
    ("1950", "1969"),
    ("1970", "1989"),
    ("1990", "2009"),
    ("2010", "2025"),
    ("1933", "2025"),  # tout ce qui suit la crise de 1929
    ("1993", "2025"),  # la période de la première version du projet
]
COSTS = {"Sans frais": 0, "0,10 %": 0.001, "0,25 %": 0.0025, "0,50 %": 0.005}


def trial(position, returns, cost=0.001):
    """Un essai : la règle contre acheter et garder, à partir du même jour et avec les mêmes frais."""
    rule = strategy_returns(position, returns, cost)
    hold = strategy_returns(pd.Series(1, index=position.index), returns, cost)
    return {
        "Règle": annual_return(rule),
        "Garder": annual_return(hold),
        "Écart": 100 * (annual_return(rule) - annual_return(hold)),  # en points, comme la marge
        "Marge": 100 * gap_error(rule, hold),
        "Chute règle": drawdowns(rule).min(),
        "Chute garder": drawdowns(hold).min(),
    }


def by_length(returns, lengths):
    """Un essai par durée de moyenne. Tous commencent le même jour, quand la plus longue moyenne est prête."""
    prices = growth_of_one(returns["market"])
    start = positions(signal(prices, max(lengths))).index[0]
    return pd.DataFrame(
        {f"{days} jours": trial(positions(signal(prices, days)).loc[start:], returns) for days in lengths}
    ).T


def by_period(position, returns, periods):
    """Un essai par période. Chacune est un nouveau départ, avec un nouveau premier achat."""
    return pd.DataFrame({f"{first}-{last}": trial(position.loc[first:last], returns) for first, last in periods}).T


def by_cost(position, returns, costs):
    """Un essai par niveau de frais, payés à chaque achat et à chaque vente."""
    return pd.DataFrame({name: trial(position, returns, cost) for name, cost in costs.items()}).T


def by_delay(position, returns):
    """La règle décide et achète le même soir, au même prix. Et si elle n'achetait que le lendemain soir ?"""
    later = positions(position)  # positions décale déjà d'un jour : on l'applique une deuxième fois
    return pd.DataFrame({"Le soir même": trial(position, returns), "Le lendemain soir": trial(later, returns)}).T


def sales(position, prices):
    """Pour chaque vente, ce que le prix a fait jusqu'au rachat : à -0.58, la règle a évité 58 % de baisse."""
    traded = trades(position)
    paid = prices.shift(1).loc[position.index][traded]  # on achète et on vend au prix de la veille au soir
    changes = paid.shift(-1) / paid - 1  # de chaque achat ou vente au suivant
    return changes[position[traded] == 0].dropna()  # seulement après une vente, et si la règle a racheté ensuite


def sales_by_period(changes, periods):
    """Les ventes de chaque période : le rachat est-il plus cher, et quelle est la plus forte baisse évitée ?"""
    table = {}
    for first, last in periods:
        part = changes.loc[first:last]  # une vente compte dans la période où elle a lieu, même rachetée après
        table[f"{first}-{last}"] = {
            "Ventes": len(part),
            "Rachats plus chers": (part > 0).sum(),
            "Surcoût moyen": part[part > 0].mean(),
            "Meilleure vente": part.min(),
            "Date": part.idxmin() if len(part) else pd.NaT,  # NaT : pas de date, car aucune vente
        }
    return pd.DataFrame(table).T


def main():
    returns = load_market()
    prices = growth_of_one(returns["market"])
    position = positions(signal(prices))
    tables = {
        "Durée de la moyenne": by_length(returns, LENGTHS),
        "Période": by_period(position, returns, PERIODS),
        "Frais par achat ou vente": by_cost(position, returns, COSTS),
        "Moment de l'achat": by_delay(position, returns),
    }

    print("Règle et Garder : gains par an. Écart et Marge : en points de gain par an.")
    formats = {
        "Règle": "{:.2%}",
        "Garder": "{:.2%}",
        "Écart": "{:+.2f}",
        "Marge": "± {:.2f}",
        "Chute règle": "{:.0%}",
        "Chute garder": "{:.0%}",
    }
    for title, table in tables.items():
        print(f"\n{title}")
        print(table.to_string(formatters={column: text.format for column, text in formats.items()}))

    print("\nVentes de la règle, et ce que le prix a fait jusqu'au rachat")
    table = sales_by_period(sales(position, prices), [("1927", "2025"), *PERIODS])
    formats = {"Surcoût moyen": "{:+.1%}", "Meilleure vente": "{:+.0%}", "Date": "{:%m/%Y}"}
    print(table.to_string(formatters={column: text.format for column, text in formats.items()}))

    chart = FOLDER / "figures" / "etape_5_essais.png"
    plot_trials(tables, "Gain par an : la règle contre acheter et garder, essai par essai", chart)
    print(f"\nGraphique enregistré  : figures/{chart.name}")


if __name__ == "__main__":
    main()
