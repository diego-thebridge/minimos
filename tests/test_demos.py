import pytest

from minimos.__main__ import CHAPTERS, main


@pytest.mark.parametrize("chapter", sorted(CHAPTERS))
def test_every_demo_runs_with_one_command(chapter, capsys):
    main(["run", str(chapter)])
    output = capsys.readouterr().out
    assert f"Capítulo {chapter}" in output


def test_chapter_2_demo_accepts_options(capsys):
    main(["run", "2", "--quantum", "4", "--variacion", "2", "--semilla", "7"])
    assert "quantum = 4" in capsys.readouterr().out


def test_list_shows_chapters(capsys):
    main(["list"])
    assert "Planificación" in capsys.readouterr().out
