"""w -> ş: Azerbaijani has no w, so in an Azerbaijani word typed the Soviet-era way a w can only be ş."""
import random

from xettat.text import english_guard, w_to_sh


def test_w_becomes_sh_in_azerbaijani_words():
    assert w_to_sh("wirin cay iwiq", set()) == "şirin cay işiq"
    assert w_to_sh("Wəki Wahin", set()) == "Şəki Şahin"
    assert w_to_sh("WƏKİ", set()) == "ŞƏKİ"


def test_english_words_links_mentions_and_mixed_case_stay():
    eng = {"windows", "show", "we"}
    text = "Windows show we www.site.az @wirin #wox sam@wmail.com WhatsApp what"
    assert w_to_sh(text, eng) == text


def test_shipped_guard_protects_english_w_words():
    g = english_guard()
    for w in ("we", "why", "windows", "interview", "wifi", "www", "low", "swift", "btw"):
        assert w in g, w


def test_length_is_unchanged():
    s = "wirin web wəhər"
    assert len(w_to_sh(s, set())) == len(s)


def test_variant_style_w_types_sh_as_w():
    from xettat.data.variants import make_w_input
    assert make_w_input("Seherde sirin cay icdik", "Şəhərdə şirin çay içdik") == "Weherde wirin cay icdik"
