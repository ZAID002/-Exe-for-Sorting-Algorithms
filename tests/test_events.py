"""
Unit tests for SortEvent and ArraySnapshot data structures.
"""
from sortlab.core.events import EventType, SortEvent, ArraySnapshot


def test_sort_event_instantiation():
    ev1 = SortEvent(
        event_type=EventType.COMPARE,
        indices=(2, 3),
        values=(15, 20),
        description="Comparing index 2 and 3"
    )
    assert ev1.event_type == EventType.COMPARE
    assert ev1.indices == (2, 3)
    assert ev1.values == (15, 20)
    assert "COMPARE" in repr(ev1)


def test_array_snapshot_clone_independence():
    snap1 = ArraySnapshot(
        step_number=1,
        data=[10, 20, 30],
        highlight_states={0: "comparing", 1: "comparing"},
        sorted_indices={2},
        auxiliary_data=[99],
        comparisons=5,
        swaps=2,
        writes=3
    )

    snap2 = snap1.clone()
    # Mutate snap1 data
    snap1.data[0] = 999
    snap1.highlight_states[0] = "swapping"
    snap1.sorted_indices.add(0)
    if snap1.auxiliary_data:
        snap1.auxiliary_data.append(100)

    # snap2 must remain unaffected
    assert snap2.data == [10, 20, 30]
    assert snap2.highlight_states[0] == "comparing"
    assert snap2.sorted_indices == {2}
    assert snap2.auxiliary_data == [99]
    assert snap2.comparisons == 5
