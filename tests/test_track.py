import json

from dataclasses import FrozenInstanceError

import pytest

from track_analytics.track import Track


@pytest.fixture
def config():

    return {
        "track_id": "test_track",

        "projection": "local_equirectangular",

        "origin": {
            "latitude_deg": 45,
            "longitude_deg": -75
        },

        "earth_radius_m": 6_371_000,

        "reference_length_m": 400,

        "gate_sequence": [
            "G0", "G1", "G0"
        ],

        "detection_parameters": {
            "band_m": 1,
            "max_interval_s": 2.5
        },

        "gates": [
            {
                "gate_id": "G0",
                "center": [0, 0],
                "c": [-5, 0],
                "d": [5, 0],
                "direction": [0, 1],
                "width_m": 10
            },
            {
                "gate_id": "G1",
                "center": [0, 100],
                "c": [-5, 100],
                "d": [5, 100],
                "direction": [0, -1],
                "width_m": 10
            }
        ]
    }
    
def test_load_json(config, tmp_path):

    path = tmp_path / "track.json"

    path.write_text(
        json.dumps(config),
        encoding="utf-8"
    )

    track = Track.load(path)

    assert track.track_id == "test_track"

    assert track.get_gate("G0").c == (-5, 0)


def test_sector_sequence(config):

    track = Track.from_dict(config)

    assert [
        (s.sector_id, s.start_gate, s.end_gate)
        for s in track.sectors
    ] == [
        (1, "G0", "G1"),
        (2, "G1", "G0")
    ]


def test_frozen_config(config):

    track = Track.from_dict(config)

    config["gates"][0]["c"][0] = 999

    assert track.get_gate("G0").c == (-5, 0)

    with pytest.raises(FrozenInstanceError):

        track.track_id = "changed"


def test_unknown_gate(config):

    with pytest.raises(KeyError):

        Track.from_dict(config).get_gate("G9")
        
@pytest.mark.parametrize(
    "field,value",
    [
        ("width_m", 20),
        ("center", [1, 0]),
        ("direction", [0, 2]),
        ("direction", [1, 0])
    ]
)
def test_invalid_gate(config, field, value):

    config["gates"][0][field] = value

    with pytest.raises(ValueError):

        Track.from_dict(config)
        
@pytest.mark.parametrize(
    "field,value",
    [
        (
            "gate_sequence",
            ["G0", "G1", "G1"]
        ),
        (
            "gate_sequence",
            ["G0", "G2", "G0"]
        ),
        ("earth_radius_m", 1),
        (
            "detection_parameters",
            {
                "band_m": 1,
                "max_interval_s": 0
            }
        )
    ]
)
def test_invalid_track(config, field, value):

    config[field] = value

    with pytest.raises(ValueError):

        Track.from_dict(config)
        
