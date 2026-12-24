"""Les graphiques doivent être enregistrés, et rester lisibles et exacts."""

import matplotlib.pyplot as plt
import pandas as pd
import pytest
from matplotlib.colors import to_hex, to_rgb

from charts import BLACK, COLORS, GREY, dollars, percent, plot_drawdowns, plot_growth, plot_trend, plot_trials

plt.rcdefaults()  # sans les réglages personnels, comme des textes plus grands : on regarde les images du projet


def check_layout(title):
    """De haut en bas : le titre, chaque ligne grise puis son graphique, et la source. Rien ne se touche."""
    figure = plt.gcf()
    width, height = figure.get_size_inches()
    assert width > height  # une image haute et étroite prendrait toute la page
    figure.canvas.draw()  # place les textes
    [title_text] = [text for text in figure.findobj(plt.Text) if text.get_text() == title]
    boxes = [title_text.get_window_extent()]
    for axis in figure.axes:
        [grey_line] = [text for text in axis.texts if text.get_color() == GREY]
        boxes += [grey_line.get_window_extent(), axis.get_window_extent()]
    source = figure.axes[-1].xaxis.label
    assert source.get_text() == "Données : Kenneth R. French Data Library"
    boxes.append(source.get_window_extent())
    for above, below in zip(boxes, boxes[1:]):
        assert above.y0 >= below.y1
    left = figure.axes[0].get_window_extent().x0
    assert [box.x0 for box in boxes] == pytest.approx([left] * len(boxes), abs=3)  # tout part du bord gauche
    for axis in figure.axes:  # le temps va de gauche à droite, et rien n'est coupé : tout ce qui est tracé se voit
        assert not axis.xaxis_inverted()
        shown, drawn = axis.viewLim, axis.dataLim
        assert shown.xmin <= drawn.xmin and drawn.xmax <= shown.xmax
        assert shown.ymin <= drawn.ymin and drawn.ymax <= shown.ymax
    for axis in figure.axes[:-1]:  # les années, ou les pourcentages, ne sont écrites qu'une fois : tout en bas
        assert not axis.get_xticklabels()
    lowest = min(label.get_window_extent().y0 for label in figure.axes[-1].get_xticklabels())
    assert lowest >= boxes[-1].y1  # puis vient la source, en dessous
    if legend := figure.axes[0].get_legend():  # elle reste sous le titre, à côté de la ligne grise, sans dépasser
        box, chart = legend.get_window_extent(), figure.axes[0].get_window_extent()
        assert box.y1 <= boxes[0].y0 and not box.overlaps(boxes[1]) and chart.x0 <= box.x0 and box.x1 <= chart.x1


def test_the_market_is_blue_and_the_rule_is_orange():
    market, rule = [to_rgb(color) for color in COLORS]  # chaque couleur en rouge, vert et bleu
    assert market[2] == max(market) and rule[0] == max(rule)


def test_plot_growth_saves_an_image(tmp_path, monkeypatch):
    monkeypatch.setattr(plt, "close", lambda figure: None)  # le graphique reste ouvert, pour l'enregistrer encore
    days = pd.date_range("2024-01-01", periods=3)
    curves = pd.DataFrame({"A": [1.0, 1.1, 1.3], "B": [1.0, 0.9, 1.2]}, index=days)
    file = tmp_path / "figures" / "test.png"
    plot_growth(curves, "Essai", file)
    # L'image est bien le graphique fini, avec son titre, et sans rien de coupé
    plt.gcf().savefig(tmp_path / "encore.png", dpi=150, bbox_inches="tight")
    assert file.read_bytes() == (tmp_path / "encore.png").read_bytes()
    check_layout("Essai")


def test_dollars_writes_an_amount_the_french_way():
    assert dollars(16126.4) == "16 126 $"


def test_percent_rounds_to_the_nearest():
    assert percent(-0.846) == "-85 %"
    assert percent(1) == "100 %"


@pytest.mark.parametrize("last_values", [(1.20, 1.21), (1.21, 1.20)])
def test_plot_growth_keeps_the_two_names_apart(tmp_path, monkeypatch, last_values):
    monkeypatch.setattr(plt, "close", lambda figure: None)  # le graphique reste ouvert, pour mesurer ses textes
    rows = [(1.0, 1.0), last_values[::-1], last_values]  # la courbe la plus haute change : seul le dernier jour compte
    curves = pd.DataFrame(rows, columns=["A", "B"], index=pd.date_range("2024-01-01", periods=3))
    plot_growth(curves, "Essai", tmp_path / "test.png")
    name_a, name_b = [text.get_window_extent() for text in plt.gcf().axes[0].texts if "$" in text.get_text()]
    assert not name_a.overlaps(name_b)


def test_plot_growth_writes_the_name_and_the_final_amount_of_each_curve(tmp_path, monkeypatch):
    monkeypatch.setattr(plt, "close", lambda figure: None)  # le graphique reste ouvert, pour lire ses textes
    days = pd.date_range("2024-01-01", periods=3)
    curves = pd.DataFrame({"A": [1.0, 30_000.0, 5.0], "B": [1.0, 0.2, 3.0]}, index=days)
    plot_growth(curves, "Essai", tmp_path / "test.png")
    axis = plt.gcf().axes[0]
    ends = {text.get_text(): text.xy for text in axis.texts}  # chaque nom est écrit au bout de sa courbe
    assert (ends["A\n5 $"], ends["B\n3 $"]) == ((days[-1], 5), (days[-1], 3))
    assert "Dividendes réinvestis, inflation non retirée, échelle logarithmique" in ends
    # Chaque courbe est tracée en entier, puis un point marque sa dernière valeur, le dernier jour
    drawn = [(line.get_color(), list(line.get_ydata())) for line in axis.lines]
    assert drawn == [(COLORS[0], [1, 30_000, 5]), (COLORS[0], [5]), (COLORS[1], [1, 0.2, 3]), (COLORS[1], [3])]
    assert [line.get_xdata()[-1] for line in axis.lines] == [curves.index[-1]] * 4
    assert axis.get_axisbelow() is True  # la grille reste derrière les courbes
    assert axis.get_yscale() == "log" and not axis.yaxis_inverted()
    assert [label.get_text() for label in axis.get_yticklabels()] == [dollars(place) for place in axis.get_yticks()]
    check_layout("Essai")


def test_plot_trend_draws_the_price_and_its_average_on_the_same_base(tmp_path, monkeypatch):
    monkeypatch.setattr(plt, "close", lambda figure: None)  # le graphique reste ouvert, pour lire ses courbes
    days = pd.date_range("2024-01-01", periods=4)
    prices = pd.Series([2.0, 2.2, 1.8, 2.4], index=days)
    average = pd.Series([1.6, 1.8, 1.9, 2.0], index=days)
    position = pd.Series([1, 1, 0, 0], index=days)
    file = tmp_path / "figures" / "test.png"
    plot_trend(prices, average, position, "Essai", file)
    # Le premier prix, 2, devient 100 : une moyenne de 1,6 devient donc 80
    axis = plt.gcf().axes[0]
    assert list(axis.lines[0].get_ydata()) == pytest.approx([100, 110, 90, 120])
    assert list(axis.lines[1].get_ydata()) == pytest.approx([80, 90, 95, 100])
    assert [line.get_color() for line in axis.lines] == [COLORS[0], COLORS[1], COLORS[0], COLORS[1]]  # courbes, points
    ends = {text.get_text(): text.xy for text in axis.texts}  # chaque nom est écrit au bout de sa courbe
    assert ends["Prix"] == (days[-1], pytest.approx(120))
    assert ends["Moyenne des\n200 derniers jours"] == (days[-1], pytest.approx(100))
    assert not axis.yaxis_inverted()
    assert "En gris, la règle est en liquidités. 100 = prix du 01/01/2024, dividendes réinvestis" in ends
    # Le gris commence le soir du deuxième jour, quand la règle vend, et va jusqu'à la fin
    corners = axis.collections[0].get_paths()[0].vertices
    grey = corners[corners[:, 1] == 1, 0]
    assert (grey.min(), grey.max()) == (axis.convert_xunits(days[1]), axis.convert_xunits(days[3]))
    check_layout("Essai")
    assert file.read_bytes().startswith(b"\x89PNG")


def test_plot_trend_keeps_the_two_names_apart(tmp_path, monkeypatch):
    monkeypatch.setattr(plt, "close", lambda figure: None)  # le graphique reste ouvert, pour mesurer ses textes
    days = pd.date_range("2024-01-01", periods=2)
    prices, average = pd.Series([1.0, 1.21], index=days), pd.Series([1.0, 1.209], index=days)
    plot_trend(prices, average, pd.Series([1, 1], index=days), "Essai", tmp_path / "test.png")
    names = [text for text in plt.gcf().axes[0].texts if text.get_color() == BLACK]
    price_name, average_name = [name.get_window_extent() for name in names]
    assert not price_name.overlaps(average_name)


def grey_share(position, file):
    """Trace quatre jours avec cette position, et renvoie la part de l'image coloriée en gris."""
    prices = pd.Series([1.0, 1.1, 0.9, 1.2], index=pd.date_range("2024-01-01", periods=4))
    plot_trend(prices, prices, pd.Series(position, index=prices.index), "Essai", file)
    red = plt.imread(file)[:, :, 0] * 255
    return (red.round() == 0xDE).mean()


def test_plot_trend_shows_even_a_single_day_in_cash(tmp_path):
    assert grey_share([1, 1, 1, 1], tmp_path / "toujours_investi.png") < 0.01
    assert grey_share([1, 1, 1, 0], tmp_path / "un_jour_en_liquidites.png") > 0.10


def test_plot_drawdowns_writes_the_worst_fall_of_each_placement(tmp_path, monkeypatch):
    monkeypatch.setattr(plt, "close", lambda figure: None)  # le graphique reste ouvert, pour lire ses textes
    falls = pd.DataFrame({"A": [0.0, -0.5, -0.2], "B": [-0.1, 0.0, -0.3]}, index=pd.date_range("2024-01-01", periods=3))
    file = tmp_path / "figures" / "test.png"
    plot_drawdowns(falls, "Essai", file)
    top, bottom = plt.gcf().axes
    assert "A : pire chute -50 %, le 02/01/2024" in [text.get_text() for text in top.texts]
    assert "B : pire chute -30 %, le 03/01/2024" in [text.get_text() for text in bottom.texts]
    # Chaque chute est dessinée jour par jour, dans sa couleur. Un point marque la pire, et les repères sont justes
    for name, axis, color, worst, day in [
        ("A", top, COLORS[0], -0.5, "2024-01-02"),
        ("B", bottom, COLORS[1], -0.3, "2024-01-03"),
    ]:
        surface = axis.collections[0]
        corners = surface.get_paths()[0].vertices.tolist()
        assert all([axis.convert_xunits(date), fall] in corners for date, fall in falls[name].items())
        assert to_hex(surface.get_facecolor()[0]) == color
        point = axis.lines[0]
        assert (point.get_color(), point.get_xdata()[0], point.get_ydata()[0]) == (color, pd.Timestamp(day), worst)
        for place, label in zip(axis.get_yticks(), axis.get_yticklabels()):
            assert label.get_text() == percent(place)
    assert top.get_ylim() == bottom.get_ylim()  # même échelle, sinon les deux étages ne se comparent pas
    assert not top.yaxis_inverted()  # une chute va vers le bas
    check_layout("Essai")
    assert file.read_bytes().startswith(b"\x89PNG")


def test_plot_trials_puts_the_market_in_blue_and_the_rule_in_orange(tmp_path, monkeypatch):
    monkeypatch.setattr(plt, "close", lambda figure: None)  # le graphique reste ouvert, pour lire ses points
    first = pd.DataFrame({"Règle": [0.10, 0.12], "Garder": [0.11, 0.09], "Marge": [2.0, 10.0]}, index=["A", "B"])
    second = pd.DataFrame({"Règle": [0.05], "Garder": [0.08], "Marge": [1.0]}, index=["C"])
    file = tmp_path / "figures" / "test.png"
    plot_trials({"Premier réglage": first, "Second réglage": second}, "Essai", file)
    top, bottom = plt.gcf().axes
    points = {line.get_color(): list(zip(line.get_ydata(), line.get_xdata())) for line in top.lines}
    assert points == {COLORS[0]: [("A", 0.11), ("B", 0.09)], COLORS[1]: [("A", 0.10), ("B", 0.12)]}
    assert [list(line.get_xdata()) for line in bottom.lines] == [[0.08], [0.05]]
    names = {line.get_color(): line.get_label() for line in top.lines}
    assert names == {COLORS[0]: "Acheter et garder", COLORS[1]: "Règle"}
    # De l'arrière vers l'avant : la bande grise, puis le point bleu, puis le point orange
    layers = sorted([*top.collections, *top.lines], key=lambda drawing: drawing.get_zorder())
    legend = [text.get_text() for text in top.get_legend().get_texts()]
    assert [drawing.get_label() for drawing in layers] == legend == ["Marge d'erreur", "Acheter et garder", "Règle"]
    # La bande grise va d'une marge sous le point bleu à une marge au-dessus : de 9 à 13 %, puis de -1 à 19 %
    red, green, blue = to_rgb(top.collections[0].get_color()[0])
    assert red == green == blue > 0.8  # un gris clair, pour que les points se voient par-dessus
    bands = [band[:, 0].tolist() for band in top.collections[0].get_segments()]
    assert bands == [pytest.approx([0.09, 0.13]), pytest.approx([-0.01, 0.19])]
    for place, label in zip(bottom.get_xticks(), bottom.get_xticklabels()):
        assert label.get_text() == f"{100 * place:g} %"  # un repère placé à 2,5 % ne doit pas s'appeler « 2 % »
    assert [label.get_text() for label in top.get_yticklabels()] == ["A", "B"]
    assert top.get_ylim() == (1.5, -0.5)  # le premier essai est en haut, et chaque ligne a toute sa place
    assert top.get_xlim() == bottom.get_xlim()  # même échelle pour tous les étages
    assert "Second réglage" in [text.get_text() for text in bottom.texts]
    check_layout("Essai")
    heights = [axis.get_window_extent().height for axis in (top, bottom)]
    assert heights[0] == pytest.approx(2 * heights[1])  # deux essais, puis un seul : chaque ligne a la même hauteur
    assert top.get_legend().get_window_extent().y0 >= top.get_window_extent().y1  # la légende ne cache aucun point
    assert file.read_bytes().startswith(b"\x89PNG")
