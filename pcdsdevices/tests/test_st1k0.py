from ophyd.sim import make_fake_device

from ..stopper import ST1K0, ST1K0Mal


def test_st1k0_mal_pvs():
    st1k0 = ST1K0Mal(name="st1k0")
    assert st1k0.state.config.state01.state_name.pvname == "ST1K0:MMS:01:STATE:Y:001:NAME_RBV"
    assert st1k0.state.config.state02.state_name.pvname == "ST1K0:MMS:01:STATE:Y:002:NAME_RBV"
    assert st1k0.absorber_vert.plc.err_code.pvname == "ST1K0:MMS:01:nErrorId_RBV"
    assert st1k0.cam_led.pvname == "ST1K0:CAM:01:LED_RBV"
    make_fake_device(ST1K0Mal)(name="fake_st1k0")


def test_st1k0_old_library_pvs_unchanged():
    st1k0 = ST1K0(name="st1k0")
    assert st1k0.state.config.state01.state_name.pvname == "ST1K0:MMS:01:STATE:01:NAME_RBV"
    assert st1k0.absorber_vert.plc.err_code.pvname == "ST1K0:MMS:01:PLC:nErrorId_RBV"
