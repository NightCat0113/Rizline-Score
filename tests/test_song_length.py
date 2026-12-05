from pathlib import Path

from tools.build_songs_index import song_length


def test_length_skips_an_unpublished_stub_chart(tmp_path: Path):
    charts = tmp_path / "charts"
    charts.mkdir()
    (charts / "chart.ConneC.SaltySalt.0.EZ.json").write_text(
        '{"bPM": 150.0, "time": 5.25}',
        encoding="utf-8",
    )
    (charts / "chart.ConneC.SaltySalt.0.HD.json").write_text(
        '{"bPM": 150.0, "time": 380.0}',
        encoding="utf-8",
    )
    assert song_length(charts, "ConneC.SaltySalt.0", 150.0, ("HD", "IN", "AT")) == 152.0
