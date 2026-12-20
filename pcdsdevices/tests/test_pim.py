import logging
from unittest.mock import Mock

import pytest
from ophyd.sim import make_fake_device

from ..pim import (
    IM2K0,
    PIM,
    PPM,
    XPIM,
    IM2K0Mal,
    IM3L0Mal,
    PIMWithBoth,
    PIMWithFocus,
    PIMWithLED,
    PPMCalibMal,
    PPMCoolSwitchMal,
    PPMMal,
    PPMPowerMeterCalib,
    XPIMMal,
)

logger = logging.getLogger(__name__)


@pytest.fixture(scope="function")
def fake_pim():
    FakePIM = make_fake_device(PIM)
    pim = FakePIM("Test:Yag", name="test")
    pim.state.state.sim_put(0)
    pim.state.state.sim_set_enum_strs(["Unknown", "DIODE", "YAG", "OUT"])
    pim.y.error_severity.sim_put(0)
    pim.y.bit_status.sim_put(0)
    pim.y.motor_spg.sim_put(2)
    return pim


@pytest.mark.timeout(5)
def test_pim_stage(fake_pim):
    logger.debug("test_pim_stage")
    pim = fake_pim
    # Should return to original position on unstage
    pim.remove()
    assert pim.removed
    pim.state.stage()
    pim.insert()
    assert pim.inserted
    pim.state.unstage()
    assert pim.removed
    pim.insert()
    assert pim.inserted
    pim.state.stage()
    pim.remove()
    assert pim.removed
    pim.state.unstage()
    assert pim.inserted


@pytest.mark.timeout(5)
def test_pim_init():
    logger.debug("test_pim_init")
    FakePIM = make_fake_device(PIM)
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_zoom="woosh")
    FakePIM("Test:Yag", name="test", prefix_det="potato")
    FakePIM("Test:Yag", name="test", prefix_zoom="potato")
    FakePIM("Test:Yag", name="test")
    FakePIM = make_fake_device(PIMWithLED)
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_zoom="woosh", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_zoom="potato", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_det="potato")
    FakePIM("Test:Yag", name="test", prefix_zoom="potato")
    FakePIM("Test:Yag", name="test")
    FakePIM = make_fake_device(PIMWithFocus)
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_zoom="woosh", prefix_focus="blur")
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_focus="blur")
    FakePIM("Test:Yag", name="test", prefix_zoom="potato", prefix_focus="blur")
    FakePIM("Test:Yag", name="test", prefix_focus="blurry")
    FakePIM("Test:Yag", name="test", prefix_det="potato")
    FakePIM("Test:Yag", name="test", prefix_zoom="potato")
    FakePIM("Test:Yag", name="test")
    FakePIM = make_fake_device(PIMWithBoth)
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_zoom="woosh", prefix_focus="blur", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_focus="blur", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_zoom="potato", prefix_focus="blur", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_focus="blurry", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_zoom="potato", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_led="shiny")
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_zoom="woosh", prefix_focus="blur")
    FakePIM("Test:Yag", name="test", prefix_det="potato", prefix_focus="blur")
    FakePIM("Test:Yag", name="test", prefix_zoom="potato", prefix_focus="blur")
    FakePIM("Test:Yag", name="test", prefix_focus="blurry")
    FakePIM("Test:Yag", name="test", prefix_det="potato")
    FakePIM("Test:Yag", name="test", prefix_zoom="potato")
    FakePIM("Test:Yag", name="test")


@pytest.mark.timeout(5)
def test_pim_subscription(fake_pim):
    logger.debug("test_pim_subscription")
    pim = fake_pim
    cb = Mock()
    pim.state.subscribe(cb, event_type=pim.state.SUB_STATE, run=False)
    pim.state.state.sim_put(2)
    assert cb.called


@pytest.mark.timeout(5)
def test_pim_disconnected():
    PIM("TST:YAG", name="tst", prefix_det="tstst")


@pytest.mark.timeout(5)
def test_ppm_disconnected():
    PPM("IM7S7:PPM", name="im7s7")


@pytest.mark.timeout(5)
def test_xpim_disconnected():
    XPIM("IM7S7:PPM", name="im7s7")


@pytest.mark.parametrize("cls", [PPMMal, PPMCalibMal, PPMCoolSwitchMal, IM3L0Mal, XPIMMal, IM2K0Mal])
def test_imager_mal_pvs(cls):
    imager = cls("IM1K0:XTES", name="imager")
    assert imager.target.config.state01.state_name.pvname == "IM1K0:XTES:MMS:STATE:Y:001:NAME_RBV"
    assert imager.target.config.state04.state_name.pvname == "IM1K0:XTES:MMS:STATE:Y:004:NAME_RBV"
    assert imager.target.arb_enable.pvname == "IM1K0:XTES:MMS:STATE:PMPS:ARB:ENABLE_RBV"
    assert imager.y_motor.plc.err_code.pvname == "IM1K0:XTES:MMS:nErrorId_RBV"
    make_fake_device(cls)("IM1K0:XTES", name="fake_imager")


def test_xpim_mal_lens_motors():
    xpim = XPIMMal("IM1K0:XTES", name="xpim")
    assert xpim.zoom_motor.plc.err_code.pvname == "IM1K0:XTES:CLZ:nErrorId_RBV"
    assert xpim.focus_motor.plc.err_code.pvname == "IM1K0:XTES:CLF:nErrorId_RBV"


@pytest.mark.parametrize("cls", [PPM, XPIM, IM2K0])
def test_imager_old_library_pvs_unchanged(cls):
    imager = cls("IM1K0:XTES", name="imager")
    assert imager.target.config.state01.state_name.pvname == "IM1K0:XTES:MMS:STATE:01:NAME_RBV"
    assert imager.y_motor.plc.err_code.pvname == "IM1K0:XTES:MMS:PLC:nErrorId_RBV"


def test_ppm_calib_mal_power_meter():
    ppm = PPMCalibMal("IM1K3:PPM", name="im1k3")
    meter = ppm.power_meter
    assert isinstance(meter, PPMPowerMeterCalib)
    assert meter.calibrated_mj.pvname == "IM1K3:PPM:SPM:MJ_RBV"
    assert meter.calibrated_base.pvname == "IM1K3:PPM:SPM:CALIB_RBV"
    assert meter.calib_offset.setpoint_pvname == "IM1K3:PPM:SPM:CALIB:OFFSET"
    assert meter.calib_mj_ratio.pvname == "IM1K3:PPM:SPM:CALIB:MJ_RATIO_RBV"
    assert meter.thermocouple.temperature.pvname == "IM1K3:PPM:SPM:STC:TEMP_RBV"
    assert not hasattr(meter, "wattage")
    fake = make_fake_device(PPMCalibMal)("IM1K3:PPM", name="fake_im1k3")
    fake.power_meter.calibrated_mj.sim_put(2.5)
    assert fake.power_meter.calibrated_uj.get() == pytest.approx(2500.0)


def test_ppm_cool_switch_mal():
    ppm = PPMCoolSwitchMal("IM1L1:PPM", name="im1l1")
    assert ppm.flow_switch.flow_ok.pvname == "IM1L1:PPM:FSW:FLOW_OK_RBV"
    assert ppm.power_meter.responsivity.pvname == "IM1L1:PPM:SPM:RESP_RBV"
    assert ppm.y_motor.plc.err_code.pvname == "IM1L1:PPM:MMS:nErrorId_RBV"


def test_im3l0_mal():
    im3l0 = IM3L0Mal("IM3L0:PPM", name="im3l0")
    assert im3l0.k2700.prefix == "IM3L0:PPM:SPM:K2700"
    assert im3l0.flow_switch.flow_ok.pvname == "IM3L0:PPM:FSW:FLOW_OK_RBV"
    assert im3l0.target.config.state04.state_name.pvname == "IM3L0:PPM:MMS:STATE:Y:004:NAME_RBV"
    make_fake_device(IM3L0Mal)("IM3L0:PPM", name="fake_im3l0")
