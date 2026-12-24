"""Tests de l'étape 5, sur de petits exemples calculés à la main."""

import pandas as pd
import pytest

from market import growth_of_one
from metrics import annual_return, gap_error
from robustness import by_cost, by_delay, by_length, by_period, sales, sales_by_period, trial
from strategy import compare, positions, signal

# Six prix : 1, 2, 3, 2, 2.4 et 4.8. Les dates sont espacées pour que les essais durent dix ans, de 2000 à 2010.
#   moyenne sur 2 jours : investi en 2000, en liquidités en 2005, investi en 2010
#   moyenne sur 3 jours : investi en 2000, en liquidités en 2005 et en 2010
DAYS = pd.to_datetime(["1997-01-01", "1998-01-01", "1999-01-01", "2000-01-01", "2005-01-01", "2010-01-01"])
RETURNS = pd.DataFrame({"market": [0, 1, 1 / 2, -1 / 3, 0.2, 1], "cash": 0.0}, index=DAYS)
POSITION = positions(signal(growth_of_one(RETURNS["market"]), days=3))


def test_a_trial_compares_the_rule_with_holding():
    result = trial(POSITION, RETURNS)
    # La règle passe de 3 à 2, puis attend. Garder passe de 3 à 4.8, après être tombé d'un tiers aussi
    assert result["Règle"] == pytest.approx((2 / 3) ** (1 / 10) - 1, abs=0.001)
    assert result["Garder"] == pytest.approx((4.8 / 3) ** (1 / 10) - 1, abs=0.001)
    assert result["Écart"] == pytest.approx(100 * (result["Règle"] - result["Garder"]))
    placements = compare(RETURNS, days=3)
    margin = gap_error(placements["Règle des 3 jours"], placements["Acheter et garder"])
    assert result["Marge"] == pytest.approx(100 * margin)
    assert (result["Chute règle"], result["Chute garder"]) == pytest.approx((-1 / 3, -1 / 3), abs=0.002)


def test_every_length_starts_on_the_same_day():
    table = by_length(RETURNS, [2, 3])
    assert table.index.tolist() == ["2 jours", "3 jours"]
    assert table["Garder"].tolist() == pytest.approx([(4.8 / 3) ** (1 / 10) - 1] * 2, abs=0.001)
    # Avec 2 jours, la règle double en 2010 : 2/3 x 2. Avec 3 jours, elle reste à 2/3
    assert table["Règle"].tolist() == pytest.approx([(4 / 3) ** (1 / 10) - 1, (2 / 3) ** (1 / 10) - 1], abs=0.001)


def test_each_period_is_a_new_start():
    days = pd.to_datetime(["2000-01-01", "2009-12-31", "2010-01-01", "2019-12-31"])
    returns = pd.DataFrame({"market": [-0.5, 0, 0, 1], "cash": 0.0}, index=days)
    in_cash = pd.Series(0, index=days)
    table = by_period(in_cash, returns, [("2000", "2009"), ("2010", "2019")])
    assert table.index.tolist() == ["2000-2009", "2010-2019"]
    assert table["Règle"].tolist() == [0, 0]  # toujours en liquidités, qui ne rapportent rien ici
    assert table["Chute règle"].tolist() == [0, 0]
    # Le marché perd la moitié en dix ans, puis double en dix ans. La chute de la première période finit avec elle
    assert table["Garder"].tolist() == pytest.approx([0.5 ** (1 / 10) - 1, 2 ** (1 / 10) - 1], abs=0.001)
    # Chaque période paie aussi son premier achat : 0,1 % de moins, dès le premier jour
    assert table["Chute garder"].tolist() == pytest.approx([-0.501, -0.001])


def test_each_purchase_and_sale_pays_the_chosen_cost():
    table = by_cost(POSITION, RETURNS, {"Sans frais": 0, "1 %": 0.01})
    # La règle achète en 2000 et vend en 2005. Garder achète une seule fois
    assert table["Règle"].tolist() == pytest.approx(
        [(2 / 3) ** (1 / 10) - 1, ((2 / 3 - 0.01) * (1 - 0.01)) ** (1 / 10) - 1], abs=0.00002
    )
    assert table["Garder"].tolist() == pytest.approx(
        [(4.8 / 3) ** (1 / 10) - 1, ((2 / 3 - 0.01) * 1.2 * 2) ** (1 / 10) - 1], abs=0.00002
    )


def test_the_usual_cost_gives_step_4_again():
    table = by_cost(POSITION, RETURNS, {"0,10 %": 0.001})
    placements = compare(RETURNS, days=3)
    assert table.loc["0,10 %", "Règle"] == annual_return(placements["Règle des 3 jours"])
    assert table.loc["0,10 %", "Garder"] == annual_return(placements["Acheter et garder"])


def test_buying_one_evening_later_moves_the_rule_by_one_day():
    table = by_delay(POSITION, RETURNS)
    assert table.index.tolist() == ["Le soir même", "Le lendemain soir"]
    assert table.loc["Le soir même"].tolist() == list(trial(POSITION, RETURNS).values())
    # Avec un soir de retard, la règle est investie en 2005 (+20 %) au lieu de 2000, puis en liquidités en 2010
    assert table.loc["Le lendemain soir", "Règle"] == pytest.approx(1.2 ** (1 / 5) - 1, abs=0.001)


def test_a_sale_is_judged_by_the_price_paid_to_buy_back():
    days = pd.date_range("2024-01-01", periods=9)
    prices = pd.Series([7.0, 9, 10, 11, 8, 12, 15, 20, 5], index=days)
    # On achète et on vend au prix de la veille au soir. La règle commence en liquidités : ce n'est pas une vente
    #   3 janvier : achat à 9
    #   4 janvier : vente à 10, et rachat à 8 le 6 janvier     = -20 %
    #   7 janvier : vente à 12, et rachat à 15 le 8 janvier    = +25 %
    #   9 janvier : vente à 20, sans rachat ensuite            = ne compte pas
    position = pd.Series([0, 1, 0, 0, 1, 0, 1, 0], index=days[1:])
    result = sales(position, prices)
    assert result.index.tolist() == [pd.Timestamp("2024-01-04"), pd.Timestamp("2024-01-07")]
    assert result.tolist() == pytest.approx([-0.2, 0.25])


def test_sales_are_counted_in_each_period():
    days = pd.to_datetime(["2000-03-01", "2002-01-01", "2005-06-01", "2007-05-01", "2009-09-01", "2012-01-01"])
    changes = pd.Series([0.01, 0, -0.3, 0.02, 0.06, -0.1], index=days)
    table = sales_by_period(changes, [("2000", "2009"), ("2010", "2019")])
    assert table.index.tolist() == ["2000-2009", "2010-2019"]
    assert table["Ventes"].tolist() == [5, 1]
    assert table["Rachats plus chers"].tolist() == [3, 0]  # racheter au même prix n'est pas racheter plus cher
    assert table.loc["2000-2009", "Surcoût moyen"] == pytest.approx(0.03)  # la moyenne de +1, +2 et +6 %
    assert table["Meilleure vente"].tolist() == [-0.3, -0.1]
    assert table["Date"].tolist() == [days[2], days[5]]


def test_a_period_without_a_sale_shows_zero():
    changes = pd.Series([-0.3], index=pd.to_datetime(["2005-06-01"]))
    table = sales_by_period(changes, [("2000", "2009"), ("2010", "2019")])
    assert table["Ventes"].tolist() == [1, 0]
    assert table.loc["2010-2019", ["Surcoût moyen", "Meilleure vente", "Date"]].isna().all()
