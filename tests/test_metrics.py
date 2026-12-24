"""Tests de l'étape 4, sur de petits exemples calculés à la main."""

import pandas as pd
import pytest

from metrics import annual_return, annual_volatility, drawdowns, gap_error, measures, sharpe_ratio, years


def up_and_down(number_of_years, gain=0.0):
    """100 jours de bourse par an, qui font +1 % puis -1 %, avec un petit gain en plus chaque jour."""
    days = pd.date_range("2000-01-01", f"{2000 + number_of_years}-01-01", periods=100 * number_of_years)
    return pd.Series([0.01 + gain, -0.01 + gain] * (50 * number_of_years), index=days)


def test_years_are_counted_with_the_dates():
    returns = pd.Series(0.0, index=pd.to_datetime(["2000-01-01", "2005-03-07", "2010-01-01"]))
    assert years(returns) == pytest.approx(10, abs=0.01)


@pytest.mark.parametrize("number_of_days", [2, 1000])
def test_doubling_in_ten_years_is_7_percent_a_year(number_of_days):
    # 1,0718 multiplié dix fois par lui-même donne 2, quel que soit le nombre de jours de bourse
    days = pd.date_range("2000-01-01", "2010-01-01", periods=number_of_days)
    returns = pd.Series(2 ** (1 / number_of_days) - 1, index=days)
    assert annual_return(returns) == pytest.approx(0.0718, abs=0.0001)


def test_risk_grows_with_the_square_root_of_time():
    # 1 % par jour, 100 jours par an : 1 % x racine de 100 = 10 % par an
    assert annual_volatility(up_and_down(1)) == pytest.approx(0.10, abs=0.001)


def test_sharpe_ratio_divides_the_extra_gain_by_the_risk():
    # 0,10 % par jour de plus que les liquidités, soit 10 % par an, pour 10 % de risque : le ratio vaut 1
    cash = pd.Series([0, 0.001] * 50, index=up_and_down(1).index)  # leur taux change d'un jour à l'autre
    returns = up_and_down(1, gain=0.001) + cash
    assert sharpe_ratio(returns, cash) == pytest.approx(1, abs=0.01)


def test_sharpe_ratio_ignores_the_days_before_the_start():
    returns = up_and_down(1, gain=0.0012)
    cash = pd.Series(0.0002, index=returns.index)
    longer_cash = pd.concat([pd.Series([0.05], index=[pd.Timestamp("1990-01-01")]), cash])
    assert sharpe_ratio(returns, longer_cash) == sharpe_ratio(returns, cash)


def test_drawdowns_measure_the_fall_since_the_last_peak():
    # 1 $ devient 1,10 $, puis 0,55 $, puis 0,66 $ : 50 % puis 40 % sous le sommet de 1,10 $
    assert drawdowns(pd.Series([0.10, -0.50, 0.20])).tolist() == pytest.approx([0, -0.50, -0.40])


def test_the_starting_dollar_counts_as_a_peak():
    assert drawdowns(pd.Series([-0.10])).tolist() == pytest.approx([-0.10])


@pytest.mark.parametrize("number_of_years, expected", [(1, 0.1645), (4, 0.0822)])
def test_four_times_more_years_halve_the_margin_of_error(number_of_years, expected):
    # Les deux placements bougent ensemble, seul leur écart compte, et il varie de 10 % par an :
    # la marge vaut 1,645 x 10 % après un an, et deux fois moins après quatre ans
    gap = up_and_down(number_of_years)
    assert gap_error(3 * gap, 2 * gap) == pytest.approx(expected, abs=0.002)


def test_measures_put_each_number_under_its_name():
    # 1 $ gagne 700 % en dix ans, avec une chute de 50 % au milieu : 1 -> 4 -> 2 -> 8
    returns = pd.Series([3.0, -0.5, 3.0], index=pd.to_datetime(["2000-01-01", "2005-01-01", "2010-01-01"]))
    result = measures(returns, returns * 0)
    assert list(result) == ["Gain par an", "Risque", "Sharpe", "Pire chute", "1 $ devient"]
    assert result["Gain par an"] == "23.11%"  # 1,2311 multiplié dix fois par lui-même donne 8
    assert result["Pire chute"] == "-50.0%"
    assert result["1 $ devient"] == "8 $"


def test_measures_show_the_risk_and_the_sharpe_ratio():
    # Les mêmes 10 % de risque et le même ratio de 1 que plus haut, à très peu près : 100 jours, c'est court
    returns = up_and_down(1, gain=0.0012)
    result = measures(returns, returns * 0 + 0.0002)
    assert (result["Risque"], result["Sharpe"]) == ("10.04%", "0.99")
