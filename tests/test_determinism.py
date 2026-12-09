# La misma semilla tiene que producir exactamente la misma ejecución.

from minimos.demos.chapter_02_scheduling import build_scenario


def run_and_get_events(seed, jitter):
    _machine, kernel, trace = build_scenario(seed=seed, quantum=6, jitter=jitter)
    kernel.run()
    return trace.events


def test_same_seed_same_execution():
    assert run_and_get_events(seed=42, jitter=3) == run_and_get_events(seed=42, jitter=3)


def test_different_seeds_can_change_the_interleaving():
    executions = {tuple(run_and_get_events(seed=seed, jitter=3)) for seed in range(5)}
    assert len(executions) > 1


def test_without_jitter_the_seed_does_not_matter():
    assert run_and_get_events(seed=1, jitter=0) == run_and_get_events(seed=2, jitter=0)
