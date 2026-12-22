from ophyd.sim import make_fake_device

from ..gbs import GratingBeamSplitterTargetMal


def test_gbs_mal_grating_period():
    gbs = make_fake_device(GratingBeamSplitterTargetMal)("PF2L0:GBS", name="fake_pf2l0")
    for index, (name, setpoint) in enumerate([("OUT", 0.0), ("TARGET1a", 33.105), ("TARGET1b", 31.605)], start=1):
        state = getattr(gbs.target.config, f"state{index:02d}")
        state.state_name.sim_put(name)
        state.setpoint.sim_put(setpoint)
    assert gbs.get_grating_period("TARGET1a") == 650e-6
    assert gbs.get_grating_period("TARGET1b") == 980e-6
