"""Les graphiques du projet."""

import matplotlib

matplotlib.use("Agg")  # on enregistre des images, sans ouvrir de fenêtre
import matplotlib.pyplot as plt

BLACK, GREY, LIGHT_GREY = "#191919", "#666666", "#e7e7e7"
COLORS = ["#257de0", "#f47230"]  # bleu puis orange, faciles à distinguer, même pour une personne daltonienne


def dollars(value):
    """Écrit un montant arrondi : 16126.4 devient « 16 126 $ »."""
    return f"{value:,.0f} $".replace(",", " ")


def percent(value):
    """Écrit un pourcentage arrondi : -0.841 devient « -84 % »."""
    return f"{100 * value:.0f} %"


def write_above(axis, text):
    """Écrit une ligne grise juste au-dessus d'un graphique."""
    axis.annotate(text, (0, 1), xycoords="axes fraction", xytext=(0, 9), textcoords="offset points", color=GREY)


def finish(figure, title, file):
    """Ajoute le titre, la source et la grille, puis enregistre l'image."""
    for axis in figure.axes:  # un seul graphique, ou plusieurs l'un au-dessus de l'autre
        axis.grid(axis="y", color=LIGHT_GREY)
        axis.set_axisbelow(True)
        axis.tick_params(colors=GREY, length=0)
        axis.tick_params(axis="x", length=5)  # un petit trait à chaque repère du bas
        axis.spines[["top", "right", "left"]].set_visible(False)
        axis.spines["bottom"].set_color("#c2c2c2")

    top, bottom = figure.axes[0], figure.axes[-1]
    top.set_title(title, loc="left", fontsize=14, fontweight="bold", color=BLACK, pad=30)
    bottom.set_xlabel("Données : Kenneth R. French Data Library", loc="left", color=GREY, labelpad=12)

    file.parent.mkdir(exist_ok=True)
    figure.savefig(file, dpi=150, bbox_inches="tight")
    plt.close(figure)


def label_end(axis, curve, text, color, va="center"):
    """Marque la fin d'une courbe par un point, et écrit son nom à côté."""
    last_day, last_value = curve.index[-1], curve.iloc[-1]
    axis.plot(last_day, last_value, "o", color=color, markersize=8, clip_on=False)
    axis.annotate(text, (last_day, last_value), xytext=(10, 0), textcoords="offset points", va=va, color=BLACK)


def plot_growth(curves, title, file):
    """Trace l'évolution de 1 $ placé. Chaque colonne de `curves` est une courbe : deux au plus, une par couleur."""
    figure, axis = plt.subplots(figsize=(10, 5.5))

    highest = curves.iloc[-1].idxmax()  # la courbe qui finit le plus haut
    for color, name in zip(COLORS, curves.columns):
        curve = curves[name]
        axis.plot(curve, color=color, linewidth=1.6)
        # Avec deux courbes, un nom s'écrit au-dessus de son point et l'autre en dessous, pour ne pas se recouvrir
        if len(curves.columns) == 1:
            place = "center"
        elif name == highest:
            place = "bottom"  # le bas du texte est à la hauteur du point
        else:
            place = "top"  # le haut du texte est à la hauteur du point
        label_end(axis, curve, f"{name}\n{dollars(curve.iloc[-1])}", color, va=place)

    axis.margins(x=0)
    # Échelle logarithmique : une hausse de 10 % prend la même hauteur en 1930 et en 2025.
    axis.set_yscale("log")
    axis.set_yticks([1, 10, 100, 1_000, 10_000], ["1 $", "10 $", "100 $", "1 000 $", "10 000 $"])
    axis.minorticks_off()
    write_above(axis, "Dividendes réinvestis, inflation non retirée, échelle logarithmique")
    finish(figure, title, file)


def plot_trend(prices, average, position, title, file):
    """Trace le prix et sa moyenne, avec un fond gris les jours où la règle est en liquidités."""
    figure, axis = plt.subplots(figsize=(10, 5.5))
    # On ramène le premier prix à 100, pour lire facilement les hausses et les baisses
    average = average / prices.iloc[0] * 100
    prices = prices / prices.iloc[0] * 100

    axis.plot(prices, color=COLORS[0], linewidth=1.6)
    axis.plot(average, color=COLORS[1], linewidth=1.6)
    label_end(axis, prices, "Prix", COLORS[0], va="bottom")
    label_end(axis, average, "Moyenne des\n200 derniers jours", COLORS[1], va="top")
    axis.fill_between(
        position.index,
        0,
        1 - position,  # 1 en liquidités, 0 investi
        step="pre",  # la position d'un jour commence la veille au soir
        transform=axis.get_xaxis_transform(),  # le gris va du bas au haut du graphique
        color="#dedede",
        linewidth=0,
        zorder=0,
    )
    axis.margins(x=0)
    first_day = f"{prices.index[0]:%d/%m/%Y}"
    write_above(axis, f"En gris, la règle est en liquidités. 100 = prix du {first_day}, dividendes réinvestis")
    finish(figure, title, file)


def plot_drawdowns(falls, title, file):
    """Trace les chutes de deux placements, un par colonne, l'un au-dessus de l'autre et à la même échelle."""
    figure, axes = plt.subplots(2, sharex=True, sharey=True, figsize=(10, 6.5))
    for axis, color, name in zip(axes, COLORS, falls.columns):
        fall = falls[name]
        worst, worst_day = fall.min(), fall.idxmin()
        axis.fill_between(fall.index, fall, color=color, linewidth=0)
        axis.plot(worst_day, worst, "o", color=color, markersize=8)
        axis.yaxis.set_major_formatter(lambda value, _: percent(value))
        axis.margins(x=0)
        write_above(axis, f"{name} : pire chute {percent(worst)}, le {worst_day:%d/%m/%Y}")
    finish(figure, title, file)


def plot_trials(tables, title, file):
    """Compare les gains par an de tous les essais : un étage par réglage, une ligne par essai."""
    sizes = [len(table) for table in tables.values()]
    space = {"hspace": 0.4}  # entre les étages, la place d'écrire le nom du réglage suivant
    figure, axes = plt.subplots(len(tables), sharex=True, figsize=(10, 9), height_ratios=sizes, gridspec_kw=space)
    for axis, size, (setting, table) in zip(axes, sizes, tables.items()):
        margin = table["Marge"] / 100
        low, high = table["Garder"] - margin, table["Garder"] + margin
        axis.hlines(table.index, low, high, color="#dedede", linewidth=14, label="Marge d'erreur")
        axis.plot(table["Garder"], table.index, "o", color=COLORS[0], markersize=9, label="Acheter et garder")
        axis.plot(table["Règle"], table.index, "o", color=COLORS[1], markersize=9, label="Règle")
        axis.set_ylim(size - 0.5, -0.5)  # le premier essai en haut, et la même hauteur pour chaque ligne
        axis.xaxis.set_major_locator(plt.MultipleLocator(0.05))  # un repère tous les 5 %, pour des nombres ronds
        axis.xaxis.set_major_formatter(lambda value, _: percent(value))
        axis.grid(axis="x", color=LIGHT_GREY)
        write_above(axis, setting)
    axes[0].legend(loc="lower right", bbox_to_anchor=(1, 1), ncols=3, frameon=False)
    finish(figure, title, file)
