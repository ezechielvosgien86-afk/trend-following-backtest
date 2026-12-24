"""Tests de l'étape 1, sur de petits exemples calculés à la main."""

import traceback
import zipfile
from http.client import IncompleteRead
from pathlib import Path

import pandas as pd
import pytest

import market

# Même forme que le vrai fichier, mais avec des chiffres inventés
EXAMPLE = """Première ligne de texte
Deuxième ligne de texte
Troisième ligne de texte

,Mkt-RF,SMB,HML,RF
19260710,   -2.00,    0.70,   -0.40,    0.012
20251230,    1.00,   -0.30,    0.60,    0.02
20251231,   -0.50,    0.20,    0.90,    0.03
20260102,    3.00,    0.10,   -0.80,    0.02

Mention de copyright
"""


@pytest.fixture
def site(monkeypatch, tmp_path):
    """Remplace le site par un fichier local, et range les données dans un dossier temporaire."""
    file = tmp_path / "factors.zip"
    with zipfile.ZipFile(file, "w") as archive:
        archive.writestr("factors.csv", EXAMPLE)
    monkeypatch.setattr(market, "URL", str(file))
    monkeypatch.setattr(market, "DATA_FILE", tmp_path / "data" / "market.csv")
    return file


def test_download_market_reads_the_file(site):
    # Le 30 décembre, le marché fait 1,00 % de plus que les liquidités (0,02 %), donc +1,02 %
    table = market.download_market()
    assert table["market"].tolist() == pytest.approx([-0.01988, 0.0102, -0.0047])
    assert table["cash"].tolist() == pytest.approx([0.00012, 0.0002, 0.0003])


def test_download_market_stops_at_the_end_of_2025(site):
    assert market.download_market().index[-1] == pd.Timestamp("2025-12-31")


def test_load_market_downloads_only_once(site):
    first = market.load_market()
    # Aucun jour ajouté ni retiré. Le 10 juillet 1926 est un samedi : la bourse ouvrait aussi ce jour-là
    assert [f"{day:%d/%m/%Y}" for day in first.index] == ["10/07/1926", "30/12/2025", "31/12/2025"]
    site.unlink()  # le site disparaît : il faut relire le fichier enregistré
    pd.testing.assert_frame_equal(market.load_market(), first)


def test_nothing_is_saved_without_connection(site, monkeypatch):
    monkeypatch.setattr(market, "URL", "http://127.0.0.1:9/factors.zip")  # personne ne répond ici
    message = r"^Données non reçues \(.+\)\. Vérifie ta connexion internet, puis relance\.$"
    with pytest.raises(RuntimeError, match=message) as stopped:
        market.load_market()
    shown = "".join(traceback.format_exception(stopped.value))
    assert shown.count("Traceback") == 1  # le message suffit, sans la longue erreur technique qui l'a causé
    assert not market.DATA_FILE.exists()


def test_nothing_is_saved_when_the_answer_is_not_the_file(site):
    site.write_text("Site en maintenance")
    with pytest.raises(RuntimeError, match="connexion"):
        market.load_market()
    assert not market.DATA_FILE.exists()


def test_nothing_is_saved_when_the_download_is_cut(site, monkeypatch):
    def cut(*arguments, **options):
        raise IncompleteRead(b"")

    monkeypatch.setattr(market.pd, "read_csv", cut)
    with pytest.raises(RuntimeError, match="connexion"):
        market.load_market()
    assert not market.DATA_FILE.exists()


def test_an_interrupted_save_leaves_no_data_file(site, monkeypatch):
    def interrupted(table, file):
        Path(file).write_text("date,market,cash\n2025-12-30,0.01")
        raise KeyboardInterrupt  # comme un Ctrl+C au milieu de l'enregistrement

    monkeypatch.setattr(pd.DataFrame, "to_csv", interrupted)
    with pytest.raises(KeyboardInterrupt):
        market.load_market()
    assert not market.DATA_FILE.exists()


def test_a_cut_data_file_is_refused(site):
    market.load_market()
    whole = market.DATA_FILE.read_text()
    message = (
        "Le fichier data/market.csv est incomplet ou abîmé : il doit finir au 2025-12-31. "
        "Supprime-le, puis relance : il sera téléchargé de nouveau. "
        "Si ce message revient, la source n'a pas ce jour : change LAST_DAY dans market.py."
    )
    for size in range(len(whole)):  # coupé à chaque endroit possible. Avec 0, le fichier est vide
        market.DATA_FILE.write_text(whole[:size])
        with pytest.raises(RuntimeError) as stopped:
            market.load_market()
        assert str(stopped.value) == message
        assert market.DATA_FILE.read_text() == whole[:size]  # le programme n'efface rien lui-même


def test_another_data_file_is_refused(site, monkeypatch):
    market.load_market()
    whole = market.DATA_FILE.read_bytes()
    # Un texte aux accents illisibles, puis le même tableau enregistré par un tableur, avec des points-virgules
    for other in ("Site fermé\n".encode("latin-1"), whole.replace(b",", b";")):
        market.DATA_FILE.write_bytes(other)
        with pytest.raises(RuntimeError, match="abîmé"):
            market.load_market()

    market.DATA_FILE.write_bytes(whole)
    monkeypatch.setattr(market, "LAST_DAY", "2025-12-30")  # l'ancien fichier va trop loin
    with pytest.raises(RuntimeError, match="il doit finir au 2025-12-30"):
        market.load_market()


def test_a_last_day_missing_from_the_source_is_explained(site, monkeypatch):
    monkeypatch.setattr(market, "LAST_DAY", "2026-01-01")  # la bourse était fermée : le fichier s'arrête la veille
    with pytest.raises(RuntimeError, match="la source n'a pas ce jour : change LAST_DAY"):
        market.load_market()


def test_growth_of_one():
    # 1 $ gagne 20 % et devient 1,20 $, puis perd 25 % et devient 0,90 $
    growth = market.growth_of_one(pd.Series([0.20, -0.25]))
    assert growth.tolist() == pytest.approx([1.20, 0.90])


@pytest.mark.skipif(not market.DATA_FILE.exists(), reason="données pas encore téléchargées")
def test_real_data_covers_the_whole_period():
    table = market.load_market()
    assert table.index[0] == pd.Timestamp("1926-07-01")
    assert table.index[-1] == pd.Timestamp("2025-12-31")
    assert table.index.is_monotonic_increasing and table.index.is_unique
    assert len(table) == 26151  # un jour de bourse par ligne : aucun trou, et aucun jour férié ajouté
    # Une donnée manquante serait notée -99.99 ou -999. Un jour avec une case vide est retiré dès le téléchargement
    assert (table > -0.5).all(axis=None)
