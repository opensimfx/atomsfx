import math
from types import SimpleNamespace

import pytest

from atmosfx.core import clouds as C


def layer(**kw):
    k = C.kind("CUMULUS")
    d = dict(kind="CUMULUS", altitude_m=k.altitude_m, thickness_m=k.thickness_m, coverage=0.4, density=k.density,
             scale_m=900.0, detail=0.6, anisotropy=0.8, wind_speed_ms=10.0, wind_dir_deg=90.0, seed=1,
             radius_m=15000.0, edge_fade=0.35)
    d.update(kw)
    return SimpleNamespace(**d)


def test_kinds_are_complete_and_physical():
    assert set(C.KINDS) == {"CUMULUS", "STRATOCUMULUS", "STRATUS", "ALTOCUMULUS", "ALTOSTRATUS", "CUMULONIMBUS", "CIRRUS"}
    for k in C.KINDS.values():
        assert 0 < k.coverage <= 1 and 0.5 <= k.stretch <= 5 and 0.6 <= k.anisotropy <= 0.9
        assert 0 < k.bottom_ramp < 1 and 0 < k.top_ramp < 1
    assert C.KINDS["CIRRUS"].altitude_m > C.KINDS["ALTOCUMULUS"].altitude_m > C.KINDS["CUMULUS"].altitude_m
    assert C.KINDS["CUMULONIMBUS"].thickness_m > 5000 and C.KINDS["CUMULONIMBUS"].anvil > 0
    with pytest.raises(KeyError):
        C.kind("soup")
    assert C.kind("cumulus").key == "CUMULUS"                       # case-insensitive


def test_coverage_threshold_is_the_quantile():
    from statistics import NormalDist
    assert C.coverage_threshold(0.5) == pytest.approx(C.FIELD_MEAN)
    assert C.coverage_threshold(0.0) > 1.0 and C.coverage_threshold(1.0) < 0.0
    seq = [C.coverage_threshold(c / 10) for c in range(1, 10)]
    assert seq == sorted(seq, reverse=True)                          # more coverage, lower threshold
    # fraction of a N(mean, sd) field above the threshold equals the coverage
    for c in (0.1, 0.4, 0.8):
        frac = 1 - NormalDist(C.FIELD_MEAN, C.FIELD_STD).cdf(C.coverage_threshold(c))
        assert frac == pytest.approx(c, abs=1e-6)


@pytest.mark.parametrize("kind", C.KINDS.values(), ids=C.KINDS.keys())
def test_layer_coverage_uses_its_own_field_statistics(kind):
    from statistics import NormalDist

    field = NormalDist(kind.field_mean, kind.field_std)
    for coverage in (0.15, 0.4, 0.7):
        values = C.socket_values(layer(kind=kind.key, coverage=coverage))
        assert 1 - field.cdf(values["Threshold"]) == pytest.approx(coverage)


def test_wind_vector_compass():
    assert C.wind_vector(10, 0) == pytest.approx((0, 10, 0), abs=1e-9)           # north = +Y
    assert C.wind_vector(10, 90) == pytest.approx((10, 0, 0), abs=1e-9)          # east = +X
    assert C.wind_vector(0, 45) == (0.0, 0.0, 0.0)


def test_seed_offsets_are_stable_and_distinct():
    assert C.seed_offset(1) == C.seed_offset(1) and C.seed_offset(1) != C.seed_offset(2)
    assert all(abs(x) <= 500 for x in C.seed_offset(7))


def test_socket_values_content():
    v = C.socket_values(layer(), "FINAL")
    assert v["Base Altitude"] == 1500.0 and v["Thickness"] == 1400.0 and v["Octaves"] == 7.0
    assert v["Frequency"] == pytest.approx(1 / 900)
    assert v["Inner Radius"] == pytest.approx(15000 * 0.65)
    assert v["Wind Velocity"] == pytest.approx((10, 0, 0), abs=1e-9)
    cu = C.kind("CUMULUS")
    assert v["Threshold"] == pytest.approx(C.coverage_threshold(0.4, cu.field_mean, cu.field_std))
    assert v["Softness"] == pytest.approx(cu.edge * cu.field_std)        # crisp cumulus edges
    assert v["Vertical Stretch"] == 1.0 and v["Anvil"] == 0.0
    assert v["Droplet Diameter"] == 20.0 and v["Ice"] == 0.0 and v["Fill"] == 0.0   # Final bounces for real
    assert C.socket_values(layer(), "DRAFT")["Fill"] > 0                         # Draft (4 bounces) keeps a fill
    assert C.socket_values(layer(kind="CIRRUS"))["Ice"] == 1.0
    cb = C.socket_values(layer(kind="CUMULONIMBUS"), "DRAFT")
    assert cb["Anvil"] > 0 and cb["Octaves"] == 2.0
    # edge fade can never reach a zero-width ramp
    assert C.socket_values(layer(edge_fade=5.0))["Inner Radius"] > 0


def test_step_rate_scale_uses_the_thin_layers_only_when_they_are_alone():
    cirrus = layer(thickness_m=900.0, density=0.003)
    dense = layer(thickness_m=1400.0, density=0.02)
    assert C.optical_depth(cirrus) == pytest.approx(1.35)
    assert C.step_rate_scale([]) == 1.0
    assert C.step_rate_scale([dense]) == 1.0
    assert C.step_rate_scale([cirrus]) > 1.0                    # thin layer: coarser steps are safe
    assert C.step_rate_scale([cirrus, dense]) == C.step_rate_scale([dense])   # the dense layer sets the rate


def test_height_profile_shapes():
    f = C.height_profile
    assert f(0.0, 0.1, 0.4) == 0.0 and f(1.0, 0.1, 0.4) == 0.0
    assert f(0.5, 0.1, 0.4) == pytest.approx(1.0)
    assert f(0.05, 0.1, 0.4) < 1.0 and f(0.95, 0.1, 0.4) < 1.0
    # flat-based cumulus: steep rise from the base, long taper to the top
    cu = C.KINDS["CUMULUS"]
    assert f(0.1, cu.bottom_ramp, cu.top_ramp) == pytest.approx(1.0) and f(0.9, cu.bottom_ramp, cu.top_ramp) < 0.2


def test_cost_estimate_scales_with_volume_and_quality():
    a, b = layer(), layer(radius_m=30000.0)
    assert C.estimate_domain_cost(b) == pytest.approx(4 * C.estimate_domain_cost(a))
    assert C.estimate_domain_cost(a, "FINAL") > C.estimate_domain_cost(a, "DRAFT")


def test_kinds_are_physical():
    for k in C.KINDS.values():
        assert 5.0 <= k.droplet_um <= 50.0                    # the Mie fit's valid range
        assert 0.0 < k.field_std < 0.2 and 0.3 < k.field_mean < 0.7
        if k.ice < 1.0:                                       # liquid clouds: 0.01-0.1 /m (Kokhanovsky 2004)
            assert 0.008 <= k.density <= 0.12, k.key
    assert C.kind("CIRRUS").density < 0.01                  # thin ice cloud, optical depth ~0.03-3
    stratus, cumulus = C.kind("STRATUS"), C.kind("CUMULUS")
    assert stratus.edge > cumulus.edge and stratus.billow < cumulus.billow   # soft sheets vs crisp lumps


def test_storm_cell_is_anchored_and_off_by_default():
    assert C.socket_values(layer())["Cell Strength"] == 0.0
    cell = layer(kind="CUMULONIMBUS", cell=1.0, cell_bearing_deg=90.0, cell_distance_m=20000.0, cell_radius_m=8000.0)
    v = C.socket_values(cell)
    assert v["Cell Center"] == pytest.approx((20000.0, 0.0, 0.0), abs=1e-6)      # bearing 90 = +X
    assert v["Cell Radius"] == 8000.0
    assert v["Cell Strength"] == pytest.approx(C.CELL_GAIN * C.kind("CUMULONIMBUS").field_std)
    assert C.socket_values(layer(cell=0.5))["Cell Strength"] == pytest.approx(0.5 * C.CELL_GAIN * C.kind("CUMULUS").field_std)


def test_fibre_follows_the_kind():
    assert C.socket_values(layer(kind="CIRRUS"))["Fibre"] > 4.0 > C.socket_values(layer())["Fibre"] == 1.0


def test_storm_only_layer_gets_a_domain_fitted_to_its_cell():
    from types import SimpleNamespace as N
    from atmosfx.core import clouds as C
    storm = N(cell=1.0, coverage=0.06, cell_bearing_deg=20.0, cell_distance_m=22000.0, cell_radius_m=9000.0,
              wind_speed_ms=6.0, wind_dir_deg=90.0, radius_m=35000.0, thickness_m=9000.0, edge_fade=0.15)
    (cx, cy), r = C.cell_domain(storm, 0.0)
    ex, ey, _ = C.cell_center(storm)
    assert (cx, cy) == (ex, ey) and r == C.CELL_DOMAIN_MARGIN * 9000.0
    (cx2, _cy2), r2 = C.cell_domain(storm, 100.0)            # 100 s at 6 m/s east: 600 m of drift
    assert abs(cx2 - (ex + 300.0)) < 1e-6 and abs(r2 - (r + 300.0)) < 1e-6
    assert C.estimate_domain_cost(storm) < 0.25 * C.estimate_domain_cost(N(**{**vars(storm), "cell": 0.0}))
    # a layer with real cover elsewhere, or no cell, keeps its full camera-following domain
    assert C.cell_domain(N(**{**vars(storm), "coverage": 0.4})) is None
    assert C.cell_domain(N(**{**vars(storm), "cell": 0.0})) is None


def test_rain_curtain_only_extends_wet_storm_cells():
    storm = layer(cell=0.8, rain_curtain=0.5, altitude_m=1400, thickness_m=5600)
    assert C.rain_depth(storm) == 1400
    assert C.socket_values(storm)["Rain Curtain"] == pytest.approx(0.4)
    wet_cost = C.estimate_domain_cost(storm)
    storm.rain_curtain = 0
    assert C.rain_depth(storm) == 0
    assert wet_cost == pytest.approx(1.25 * C.estimate_domain_cost(storm))
    assert C.rain_depth(layer(rain_curtain=1, cell=0)) == 0
    assert C.rain_depth(layer(rain_curtain=1, cell=1, altitude_m=0)) == 0
    assert C.socket_values(layer())["Rain Curtain"] == 0
