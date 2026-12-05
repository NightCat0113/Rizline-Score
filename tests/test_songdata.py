import random
from pathlib import Path

from bot.services.songdata import SongIndex, illustration_path, normalize


ROOT = Path(__file__).resolve().parents[1]


def _index() -> SongIndex:
    return SongIndex.load(ROOT / "bot" / "static" / "songs_index.json")


def test_connec_length_uses_the_published_chart():
    index = _index()
    song = index.by_asset["ConneC.SaltySalt.0"]
    assert song.length_seconds == 152.0


def test_normalize_matches_letters_and_numbers():
    assert normalize("LINK x LIN＃S") == "linkxlins"
    assert normalize("竹") == "竹"


def test_pastel_lines_resolves_with_designer():
    index = _index()
    song, alternatives = index.resolve("Pastel Lines")
    assert alternatives == []
    assert song is not None
    assert song.asset_id == "PastelLines.RekuMochizuki.0"
    assert song.charts["EZ"].level == 1.0
    assert song.charts["EZ"].designer == "NerSAN"
    assert song.charts["IN"].designer == "百九十八"
    assert song.disc_name
    assert song.bpm == 150
    assert song.length_seconds is not None
    assert 100 < song.length_seconds < 140
    assert song.illustrator == "山山奇"
    assert song.series_index is None
    bamboo, _bamboo_alternatives = index.resolve("竹")
    assert bamboo is not None
    sp = bamboo.charts["SP"]
    assert sp.level_text == "竹"
    assert sp.track_id == "Bamboo.rissyuu.1"
    assert sp.hit == 1048
    assert sp.combo == 4168
    assert sp.score == 1015600
    assert sp.riz_hit == 156
    assert sp.designer.startswith("竹竹")
    dot = index.by_asset["DotLinefeatななひら.A39沙包Pななひら.0"]
    assert dot.charts["SP"].designer == "Dot --> Line"
    inevitability = index.by_asset["Inevitability.kuro.0"]
    assert inevitability.charts["SP"].designer == "→↘↓↙←"
    turning, _alternatives = index.resolve("Turning POINT")
    assert turning is not None
    assert turning.series_index == 10001
    assert turning.series_name == "Paradigm: Reboot"
    assert all(len(item.asset_id) <= 100 for item in index.songs)


def test_original_songs_are_flagged():
    index = _index()
    flagged = [song for song in index.songs if song.original]
    assert len(flagged) == 31
    assert sum(song.original == "Rizline Original" for song in flagged) == 26
    assert sum(song.original == "Pigeon Games Original" for song in flagged) == 4
    pastel = index.by_asset["PastelLines.RekuMochizuki.0"]
    assert pastel.original == "Rizline Original"
    assert pastel.original_with == ""
    clock = index.by_asset["ClockParadox.WyvernP.0"]
    assert clock.original == "Pigeon Games Original"
    paradial = index.by_asset["ParadialResonator.RekuMochizuki.0"]
    assert paradial.original == "Collaboration Original"
    assert paradial.original_with == "Paradigm: Reboot"


def test_alias_and_autocomplete_search():
    index = _index()
    song, _alternatives = index.resolve("bamboo")
    assert song is not None
    assert song.title == "竹"
    hits = index.search("gleam", limit=5)
    assert hits and hits[0].title.lower().startswith("gleam")


def test_charts_in_range_and_random_chart():
    index = _index()
    pastel = index.by_asset["PastelLines.RekuMochizuki.0"]
    easy = index.charts_in_range(1.0, 1.0, "EZ")
    assert (pastel, pastel.charts["EZ"]) in easy
    assert all(chart.difficulty == "EZ" and chart.level == 1.0 for _song, chart in easy)
    swapped = index.charts_in_range(2.0, 1.0, "EZ")
    assert swapped
    assert swapped[0][1].level <= swapped[-1][1].level
    assert index.charts_in_range(19.0, 20.0, "EZ") == []
    picked = index.random_chart(min_level=1.0, max_level=1.0, difficulty="EZ", rng=random.Random(1))
    assert picked is not None
    assert picked[1].difficulty == "EZ"
    assert index.random_chart(min_level=19.0, max_level=20.0, difficulty="EZ") is None


def test_illustration_is_optional():
    index = _index()
    song, _alternatives = index.resolve("Pastel Lines")
    assert song is not None
    path = illustration_path(song, ROOT / "output" / "illust_HiRes", ROOT / "output" / "illust")
    if (ROOT / "output" / "illust_HiRes").is_dir():
        assert path is not None
        assert path.is_file()
