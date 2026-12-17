# Prove automatiche di Scriba, i menu in ordine d'uso.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, modalità auto).
# Nate con la 3.1.0, issue 5: le scelte arrivano dalla sorgente delle scelte
# di GBUtils, che riceve le voci nell'ordine in cui menu le mostrerebbe.

import json
import os
import sys

import GBUtils
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import scriba


@pytest.fixture
def scelte(tmp_path, monkeypatch):
    """Contatori su un file temporaneo, e una sorgente che sceglie dalla
    lista data e annota l'ordine delle voci ricevute."""
    monkeypatch.setattr(scriba, "FILE_MENU", str(tmp_path / "scriba_menu.json"))
    monkeypatch.setattr(scriba, "_frequenze", {"dati": None, "salvato": None})
    stato = {"da_fare": [], "ordini": []}

    def sorgente(tipo, voci, p, empty_enter):
        stato["ordini"].append([k for k, _ in voci])
        return stato["da_fare"].pop(0)

    GBUtils.sorgente_delle_scelte(sorgente)
    yield stato
    GBUtils.sorgente_delle_scelte(None)


def scegli(nome, d):
    return scriba.scegli_in_ordine_d_uso(nome, d, show=True, keyslist=True)


def test_senza_contatori_l_ordine_e_alfabetico(scelte):
    scelte["da_fare"] = ["vedi"]
    assert scegli("principale", scriba.MENU_PRINCIPALE) == "vedi"
    assert scelte["ordini"][0][:3] == [".", "backup", "controlla"]


def test_la_voce_usata_sale_in_cima_e_il_punto_non_conta(scelte):
    scelte["da_fare"] = ["vedi", "vedi", "backup", ".", "."]
    for _ in range(5):
        scegli("principale", scriba.MENU_PRINCIPALE)
    assert scelte["ordini"][-1][:3] == ["vedi", "backup", "."]
    assert scriba.frequenze("principale") == {"vedi": 1.911, "backup": 1.0}


def test_i_due_menu_hanno_contatori_separati(scelte):
    scelte["da_fare"] = ["vedi", "aggiungi"]
    scegli("principale", scriba.MENU_PRINCIPALE)
    scegli("modifica", scriba.MENU_MODIFICA)
    assert scriba.frequenze("principale") == {"vedi": 1.0}
    assert scriba.frequenze("modifica") == {"aggiungi": 1.0}


def test_i_contatori_si_salvano_e_si_rileggono(scelte):
    scelte["da_fare"] = ["backup"]
    scegli("principale", scriba.MENU_PRINCIPALE)
    with open(scriba.FILE_MENU, encoding="utf-8") as f:
        assert json.load(f) == {"principale": {"backup": 1.0}}
    scriba._frequenze["dati"] = None
    assert scriba.frequenze("principale") == {"backup": 1.0}


def test_un_file_rovinato_vale_vuoto(scelte):
    with open(scriba.FILE_MENU, "w", encoding="utf-8") as f:
        f.write("non e' json")
    assert scriba.frequenze("principale") == {}
