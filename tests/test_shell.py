from minimos.demos.chapter_08_shell import SCRIPTED_SESSION, WELCOME_TEXT, boot_shell
from minimos.kernel.console import Console


def run(tmp_path, lines, name="disco.img", **options):
    console = Console(list(lines))
    machine, kernel, trace = boot_shell(tmp_path / name, console, **options)
    return console.output, kernel, trace


def test_scripted_session(tmp_path):
    output, _kernel, _trace = run(tmp_path, SCRIPTED_SESSION)
    assert WELCOME_TEXT in output
    assert "pan\nleche\n$ " in output          # cat /tmp/lista.txt
    assert "lista.txt" in output                # ls /tmp
    assert "hola, mundo\n" in output
    assert "sh: no existe la orden" in output   # rm no existe


def test_empty_lines_do_not_run_anything(tmp_path):
    output, _kernel, trace = run(tmp_path, ["", "", "echo x"])
    assert output.count("$ ") == 4
    assert len(trace.events_of_kind("exec")) == 1


def test_shell_exits_cleanly_when_input_ends(tmp_path):
    _output, kernel, trace = run(tmp_path, ["echo x"])
    shell_exit = [dict(e.details) for e in trace.events_of_kind("exit") if dict(e.details)["pid"] == 1]
    assert shell_exit[0]["status"] == 0
    assert trace.events_of_kind("idle")


def test_shell_session_is_deterministic(tmp_path):
    first = run(tmp_path, SCRIPTED_SESSION, name="a.img", seed=5, jitter=3)
    second = run(tmp_path, SCRIPTED_SESSION, name="b.img", seed=5, jitter=3)
    assert first[0] == second[0]
    assert [(e.instruction_count, e.kind, e.details) for e in first[2].events] == \
        [(e.instruction_count, e.kind, e.details) for e in second[2].events]
