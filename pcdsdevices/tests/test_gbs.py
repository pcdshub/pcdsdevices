from ophyd.sim import make_fake_device

from ..gbs import GratingBeamSplitterTarget, GratingBeamSplitterTargetMal


def test_gbs_mal_pvs():
    gbs = GratingBeamSplitterTargetMal("PF2L0:GBS", name="pf2l0")
    assert gbs.target.state.setpoint_pvname == "PF2L0:GBS:MMS:STATE:SET"
    assert gbs.target.config.state01.state_name.pvname == "PF2L0:GBS:MMS:STATE:Y:001:NAME_RBV"
    assert gbs.target.config.state10.state_name.pvname == "PF2L0:GBS:MMS:STATE:Y:010:NAME_RBV"
    assert gbs.target.config.state10.setpoint.pvname == "PF2L0:GBS:MMS:STATE:Y:010:SETPOINT_RBV"
    assert gbs.target.arb_enable.pvname == "PF2L0:GBS:MMS:STATE:PMPS:ARB:ENABLE_RBV"
    assert gbs.y_motor.plc.err_code.pvname == "PF2L0:GBS:MMS:Y:nErrorId_RBV"
    assert gbs.rtd1.temperature.pvname == "PF2L0:GBS:RTD:01:TEMP_RBV"
    old = GratingBeamSplitterTarget("PF2L0:GBS", name="old")
    assert old.target.config.state01.state_name.pvname == "PF2L0:GBS:MMS:STATE:01:NAME_RBV"


def test_gbs_mal_grating_period():
    gbs = make_fake_device(GratingBeamSplitterTargetMal)("PF2L0:GBS", name="fake_pf2l0")
    for index, (name, setpoint) in enumerate([("OUT", 0.0), ("TARGET1a", 33.105), ("TARGET1b", 31.605)], start=1):
        state = getattr(gbs.target.config, f"state{index:02d}")
        state.state_name.sim_put(name)
        state.setpoint.sim_put(setpoint)
    assert gbs.get_grating_period("TARGET1a") == 650e-6
    assert gbs.get_grating_period("TARGET1b") == 980e-6
