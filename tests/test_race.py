import pytest

from track_analytics.race import RaceEngine


@pytest.fixture
def engine():

    return RaceEngine(
        ("G0", "G1", "G2", "G0")
    )
    
def test_normal_lap(engine):

    assert engine.update("G0", 0) is None
    assert engine.active_sector_id == 1

    assert engine.update("G1", 10) is None
    assert engine.active_sector_id == 2

    assert (
        engine.provisional_sectors[0].duration_s
        == 10
    )

    assert engine.update("G2", 25) is None

    lap = engine.update("G0", 40)

    assert lap.sequence_valid
    assert lap.duration_s == 40

    assert [
        s.duration_s
        for s in lap.sectors
    ] == [10, 15, 15]

    assert engine.active_lap_id == 2
    assert engine.active_sector_id == 1

@pytest.mark.parametrize(
    "middle",
    [
        ("G2",),
        ("G2", "G1"),
        ("G1", "G1", "G2"),
        ()
    ]
)
def test_invalid_sequence_and_recovery(
    engine,
    middle
):

    engine.update("G0", 0)

    for i, gate in enumerate(
        middle,
        start=1
    ):

        engine.update(gate, i)

    lap = engine.update("G0", 10)

    assert not lap.sequence_valid
    assert lap.sectors == ()

    assert engine.active_lap_id == 2

    # Verify recovery on the following lap

    engine.update("G1", 11)
    engine.update("G2", 12)

    assert engine.update(
        "G0", 13
    ).sequence_valid
    
def test_wait_for_start(engine):

    assert engine.update("G1", 0) is None

    assert engine.active_lap_id is None
    assert engine.expected_gate == "G0"

    engine.update("G0", 1)

    assert engine.active_lap_id == 1


def test_incomplete_lap(engine):

    assert engine.update("G0", 0) is None
    assert engine.update("G1", 10) is None
    assert engine.update("G2", 20) is None

    assert engine.active_sector_id == 3

    assert len(
        engine.provisional_sectors
    ) == 2


def test_reject_out_of_order(engine):

    engine.update("G0", 10)

    with pytest.raises(ValueError):

        engine.update("G1", 9)

    assert engine.expected_gate == "G1"


def test_unknown_gate(engine):

    with pytest.raises(ValueError):

        engine.update("G9", 0)

    assert engine.active_lap_id is None


def test_reset(engine):

    engine.update("G0", 10)

    engine.reset()

    assert engine.active_lap_id is None

    assert engine.update("G0", 0) is None

