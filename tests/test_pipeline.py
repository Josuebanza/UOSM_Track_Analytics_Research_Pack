import numpy as np
import pytest
from track_analytics.telemetry import TelemetrySession
from track_analytics.adapters import load_normalized_csv
from track_analytics.track import Track
from track_analytics.geometry import EARTH_RADIUS_M
from track_analytics.pipeline import AnalysisConfig, analyze_session


@pytest.fixture
def circuit():
    return Track.from_dict({"track_id":"test", "projection":"local_equirectangular",
        "origin":{"latitude_deg":0, "longitude_deg":0}, "earth_radius_m":EARTH_RADIUS_M,
        "reference_length_m":80, "gate_sequence":["G0","G1","G0"],
        "detection_parameters":{"band_m":1,"max_interval_s":2.5},
        "gates":[{"gate_id":"G0","center":[0,0],"c":[-5,0],"d":[5,0],"direction":[0,1],"width_m":10},
                 {"gate_id":"G1","center":[20,20],"c":[15,20],"d":[25,20],"direction":[0,-1],"width_m":10}]})


@pytest.fixture
def session():
    # One complete rectangular lap, then the beginning of the next.
    xy = np.array([[0,-4],[0,4],[0,24],[20,24],[20,16],[20,-4],[0,-4],[0,4],[0,24]])
    deg = np.degrees(xy / EARTH_RADIUS_M)
    t = np.arange(len(xy), dtype=float)
    return TelemetrySession(t, deg[:,1], deg[:,0], np.full(len(t),10.), np.full(len(t),360.))


@pytest.fixture
def config():
    return AnalysisConfig(60,100,5,10,spatial_resolution_m=10)


def test_complete_pipeline(session, circuit, config):
    r = analyze_session(session,circuit,config)
    assert len(r.gate_events) == 3
    assert len(r.laps) == 1 and r.laps[0]["lap_valid"]
    assert r.laps[0]["gps_distance_m"] == pytest.approx(96)
    assert len(r.sectors) == 2
    assert len(r.lap_performance) == 1
    assert r.lap_performance[0]["energy_Wh"] == pytest.approx(.6)
    assert sum(s["energy_Wh"] for s in r.sector_performance) == pytest.approx(.6)
    assert sum(s["energy_Wh"] for s in r.spatial_performance) == pytest.approx(.6)
    assert sum(s["energy_Wh"] for s in r.driving_phases) == pytest.approx(.6)
    assert len(r.vehicle_dynamics) == 2
    assert r.diagnostics["active_lap_id"] == 2


def test_no_complete_lap(session,circuit,config):
    s = TelemetrySession(session.elapsed_s[:4],session.latitude_deg[:4],session.longitude_deg[:4])
    r = analyze_session(s,circuit,config)
    assert not r.laps and not r.spatial_performance
    assert r.diagnostics["valid_laps"] == 0


def test_invalid_lap(session,circuit):
    r = analyze_session(session,circuit,AnalysisConfig(100,200,5,10))
    assert len(r.laps) == 1 and not r.laps[0]["lap_valid"]
    assert not r.sectors and not r.lap_performance


def test_missing_signals(session,circuit,config):
    s = TelemetrySession(session.elapsed_s,session.latitude_deg,session.longitude_deg)
    r = analyze_session(s,circuit,config)
    assert len(r.sectors) == 2 and len(r.matching_quality) == 2
    assert not r.lap_performance and not r.driving_phases and not r.spatial_performance


def test_gap_policy(session,circuit):
    r = analyze_session(session,circuit,AnalysisConfig(60,100,5,10,max_telemetry_gap_s=.5))
    assert len(r.sectors) == 2 and not r.lap_performance and not r.spatial_performance


def test_static_gps(circuit,config):
    r = analyze_session(TelemetrySession([0,1],[0,0],[0,0]),circuit,config)
    assert not r.gate_events and r.diagnostics["gps_points"] == 1


@pytest.mark.parametrize("times,lat,lon",[([0,0],[0,0],[0,0]),([0,1],[0,np.nan],[0,0]),([0,1],[0,91],[0,0]),([0,1],[0],[0,0])])
def test_invalid_session(times,lat,lon):
    with pytest.raises(ValueError):
        TelemetrySession(times,lat,lon)


def test_csv_adapter(tmp_path):
    path = tmp_path / "session.csv"
    path.write_text("elapsed_s,gps_latitude,gps_longitude,speed_ms,power_W,ignored\n0,1,2,3,4,x\n1,1,2,3,4,y\n")
    s = load_normalized_csv(path)
    np.testing.assert_allclose(s.speed_ms,[3,3])
    assert not s.elapsed_s.flags.writeable


def test_csv_missing_column(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("elapsed_s,gps_latitude\n0,0\n1,0\n")
    with pytest.raises(ValueError,match="Missing CSV columns"):
        load_normalized_csv(path)
