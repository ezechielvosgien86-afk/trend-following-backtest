"""Tests des étapes 2 à 4, sur de petits exemples calculés à la main."""

import pandas as pd
import pytest

from strategy import compare, moving_average, positions, signal, strategy_returns, trades

# Six jours de prix, avec une moyenne sur 3 jours au lieu de 200 :
#   3 janvier : prix 3, moyenne 2,00 -> au-dessus, investi
#   4 janvier : prix 2, moyenne 2,33 -> en dessous, en liquidités
#   5 janvier : prix 1, moyenne 2,00 -> en dessous, en liquidités
#   6 janvier : prix 5, moyenne 2,67 -> au-dessus, investi
PRICES = pd.Series([1.0, 2.0, 3.0, 2.0, 1.0, 5.0], index=pd.date_range("2024-01-01", periods=6))


def test_moving_average_waits_until_it_has_enough_days():
    average = moving_average(PRICES, days=3)
    assert average.index[0] == pd.Timestamp("2024-01-03")
    assert average.tolist() == pytest.approx([2, 7 / 3, 2, 8 / 3])


def test_signal_compares_the_price_with_its_average():
    assert signal(PRICES, days=3).tolist() == [1, 0, 0, 1]


def test_a_price_equal_to_its_average_is_not_above_it():
    assert signal(pd.Series([1.0, 1.0, 1.0]), days=3).tolist() == [0]


def test_a_price_barely_above_its_average_is_above_it():
    assert signal(pd.Series([1.0, 1.0, 1.0001]), days=3).tolist() == [1]


def test_the_rule_uses_200_days_by_default():
    prices = pd.Series(range(1, 202), dtype=float)  # 201 prix : deux moyennes de 200 jours, donc deux décisions
    assert len(moving_average(prices)) == 2
    assert len(signal(prices)) == 2


def test_position_is_the_decision_of_the_evening_before():
    position = positions(signal(PRICES, days=3))
    assert position.index[0] == pd.Timestamp("2024-01-04")
    assert position.tolist() == [1, 0, 0]


def test_trades_include_the_first_purchase():
    assert trades(pd.Series([1, 0, 0, 1])).tolist() == [True, True, False, True]


def test_starting_in_cash_is_not_a_trade():
    assert trades(pd.Series([0, 0, 1])).tolist() == [False, False, True]


@pytest.mark.parametrize("day", ["2024-01-04", "2024-01-05", "2024-01-06"])
def test_a_position_never_depends_on_the_future(day):
    # À partir de ce jour, on invente deux futurs opposés : une envolée et un krach.
    # Jusqu'à ce jour compris, la règle doit tenir les mêmes positions dans les deux.
    rise, crash = PRICES.copy(), PRICES.copy()
    rise.loc[day:] = 100
    crash.loc[day:] = 0.01
    before_rise = positions(signal(rise, days=3)).loc[:day]
    before_crash = positions(signal(crash, days=3)).loc[:day]
    assert before_rise.tolist() == before_crash.tolist()


# Étape 3. Les liquidités rapportent 0,01 % le 4 janvier et 0,02 % les autres jours. Un achat ou une vente coûte 0,10 %.
#   1er janvier : la règle n'a pas encore commencé, ce jour ne compte pas
#   2 janvier : achat         -> marché +1 %, frais 0,10 %            = +0,90 %
#   3 janvier : on garde      -> marché -2 %                          = -2,00 %
#   4 janvier : vente         -> liquidités +0,01 %, frais 0,10 %     = -0,09 %
#   5 janvier : nouvel achat  -> marché +1 %, frais 0,10 %            = +0,90 %
DAYS = pd.date_range("2024-01-01", periods=5)
CASH = [0.0002, 0.0002, 0.0002, 0.0001, 0.0002]
RETURNS = pd.DataFrame({"market": [0.05, 0.01, -0.02, 0.03, 0.01], "cash": CASH}, index=DAYS)
POSITION = pd.Series([1, 1, 0, 1], index=DAYS[1:])


def test_each_day_earns_the_market_or_the_cash_rate_minus_the_costs():
    result = strategy_returns(POSITION, RETURNS)
    assert result.index.equals(POSITION.index)
    assert result.tolist() == pytest.approx([0.009, -0.02, -0.0009, 0.009])


def test_without_costs():
    assert strategy_returns(POSITION, RETURNS, cost=0).tolist() == pytest.approx([0.01, -0.02, 0.0001, 0.01])


def test_starting_in_cash_costs_nothing():
    position = pd.Series([0, 1], index=DAYS[3:])
    assert strategy_returns(position, RETURNS).tolist() == pytest.approx([0.0001, 0.009])


def test_always_invested_gives_the_market_minus_the_first_purchase():
    always_invested = pd.Series(1, index=DAYS)
    assert strategy_returns(always_invested, RETURNS).tolist() == pytest.approx([0.049, 0.01, -0.02, 0.03, 0.01])


def test_the_rule_misses_the_rise_that_makes_it_buy():
    # Le 5 janvier au soir, le prix est sous sa moyenne. Le 6, il passe de 1 à 5 et finit au-dessus.
    # La règle n'achète que pour le lendemain : le 6, elle ne gagne que les liquidités.
    returns = pd.DataFrame({"market": PRICES.pct_change(), "cash": 0.0001})
    result = strategy_returns(positions(signal(PRICES, days=3)), returns)
    assert result.loc["2024-01-06"] == pytest.approx(0.0001)


def test_a_fixed_mix_earns_a_share_of_the_market_and_a_share_of_the_cash_rate():
    # Moitié actions, moitié liquidités : (1 % + 0,02 %) / 2, moins 0,05 % de frais car on n'achète que la moitié
    half = pd.Series(0.5, index=DAYS[1:3])
    assert strategy_returns(half, RETURNS, cost=0.0005).tolist() == pytest.approx([0.0046, -0.0099])


def test_compare_follows_the_three_placements_from_the_same_day():
    # Les six jours de prix du début, écrits en rendements. La règle est investie le 4 janvier, puis en liquidités
    returns = pd.DataFrame({"market": [0, 1, 1 / 2, -1 / 3, -1 / 2, 4], "cash": 0.0001}, index=PRICES.index)
    placements = compare(returns, days=3)
    assert placements.index[0] == pd.Timestamp("2024-01-04")
    assert placements["Acheter et garder"].tolist() == pytest.approx([-1 / 3 - 0.001, -1 / 2, 4])
    assert placements["Règle des 3 jours"].tolist() == pytest.approx([-1 / 3 - 0.001, 0.0001 - 0.001, 0.0001])
    # Investie un jour sur trois, la règle est comparée à un mélange qui garde toujours un tiers d'actions
    mix = placements["Mélange fixe, 33% d'actions"]
    cash = 0.0001 * 2 / 3
    assert mix.tolist() == pytest.approx([(-1 / 3 - 0.001) / 3 + cash, -1 / 6 + cash, 4 / 3 + cash])
