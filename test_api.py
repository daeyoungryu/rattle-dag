import struct
from random import Random

import pytest
from rattle_dag import dependency_layers
from toposort import CircularDependencyError, toposort


def test_dependency_layers_and_unchanged_inputs():
    graph = {5: {5}, 0: {0, 1, 2}, 1: {2}, 2: set(), 3: {2}, 4: {0, 3}}
    before = {k: v.copy() for k, v in graph.items()}
    assert dependency_layers({}) == []
    assert (
        dependency_layers(graph) == list(toposort(graph)) == [{2, 5}, {1, 3}, {0}, {4}]
    )
    assert before == graph


def test_dependency_layers_random_relabelings():
    rng = Random(720)
    for n in [1, 3, 5, 17, 111, 240]:
        order = rng.sample(range(n), n)
        graph = {
            job: set(rng.sample(order[:i], rng.randint(0, min(i, 15))))
            for i, job in enumerate(order)
        }
        assert dependency_layers(graph) == list(toposort(graph))


def test_cycles_raise_instead_of_returning_partial_layers():
    graph = {0: set(), 1: {0, 2}, 2: {1}}
    with pytest.raises(CircularDependencyError):
        list(toposort(graph))
    with pytest.raises(ValueError, match="Circular"):
        dependency_layers(graph)


@pytest.mark.parametrize(
    "graph", [{1: set()}, {False: set()}, {0: {-1}}, {0: {1}}, {0: {0.0}}]
)
def test_bad_keys_or_dependencies(graph):
    with pytest.raises(ValueError):
        dependency_layers(graph)


def test_dependency_limits():
    with pytest.raises(TypeError):
        dependency_layers({0: []})
    with pytest.raises(ValueError):
        dependency_layers(dict.fromkeys(range(100001), set()))
    with pytest.raises(ValueError):
        dependency_layers(dict.fromkeys(range(1001), set(range(1000))))


def test_reject_foreign_operation():
    import pytest
    import rattle_dag as local

    with pytest.raises(local.InvalidInput):
        local._send(bytearray(struct.pack("<III", 9999, 0, 0)))
