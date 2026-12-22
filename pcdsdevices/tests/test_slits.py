import logging
import time
from unittest.mock import Mock

import pytest
from ophyd.sim import make_fake_device

from ..sensors import RTD
from ..slits import (
    BeckhoffSlitPositioner,
    BeckhoffSlits,
    LusiSlits,
    PowerSlits,
    SimLusiSlits,
    SL2K4Slits,
    TwinCATMREPowerSlits,
    TwinCATMRESlits,
)

logger = logging.getLogger(__name__)


@pytest.fixture(scope="function")
def fake_slits():
    FakeSlits = make_fake_device(LusiSlits)
    slits = FakeSlits("TST:JAWS:", name="Test Slits", input_branches=["X0"], output_branches=["X0"])
    # Set centers
    slits.xcenter.readback.sim_put(0.0)
    slits.ycenter.readback.sim_put(0.0)
    # Set limits
    slits.xwidth.setpoint.sim_set_limits((-100.0, 100.0))
    slits.ywidth.setpoint.sim_set_limits((-100.0, 100.0))
    # Initialize dmov
    slits.xwidth.done.sim_put(0)
    slits.ywidth.done.sim_put(0)
    return slits


@pytest.fixture(scope="function")
def fake_beckhoff_slits():
    FakeBeckhoffSlits = make_fake_device(BeckhoffSlits)
    slits = FakeBeckhoffSlits("TST:BKSLITS", name="test_slits", input_branches=["X0"], output_branches=["X0"])
    return slits


@pytest.fixture
def fake_sl2k4_slits():
    FakeSlits = make_fake_device(SL2K4Slits)
    return FakeSlits(prefix="SL2K4:SCATTER", cam="IM6K4:PPM:CAM", data_source="IMAGE2", name="sl2k4_slits")


def test_slit_states(fake_slits):
    logger.debug("test_slit_states")
    slits = fake_slits
    # Wide open
    slits.xwidth.readback.sim_put(20.0)
    slits.ywidth.readback.sim_put(20.0)
    assert slits.removed
    assert not slits.inserted

    # Closed
    slits.xwidth.readback.sim_put(-5.0)
    slits.ywidth.readback.sim_put(-5.0)
    assert not slits.removed
    assert slits.inserted


def test_slit_motion(fake_slits):
    logger.debug("test_slit_motion")
    slits = fake_slits
    # Uneven motion
    status = slits.move((5.0, 10.0))
    assert slits.xwidth.setpoint.get() == 5.0
    assert slits.ywidth.setpoint.get() == 10.0
    assert not status.done
    # Manually complete move
    slits.xwidth.readback.sim_put(5.0)
    slits.xwidth.done.sim_put(1)
    slits.ywidth.readback.sim_put(10.0)
    slits.ywidth.done.sim_put(1)
    status.wait(timeout=1)
    assert status.done and status.success
    # Reset DMOV flags
    slits.xwidth.done.sim_put(0)
    slits.ywidth.done.sim_put(0)

    status = slits.remove(40.0)
    # Command was registered
    assert slits.xwidth.setpoint.get() == 40.0
    assert slits.ywidth.setpoint.get() == 40.0
    # Status object reports done at correct moment
    assert not status.done
    # Manually complete move
    slits.xwidth.readback.sim_put(40.0)
    slits.xwidth.done.sim_put(1)
    slits.ywidth.readback.sim_put(40.0)
    slits.ywidth.done.sim_put(1)
    status.wait(timeout=1)
    assert status.done and status.success


def test_slit_interface():
    logger.debug("test_slits_interface")
    slits = SimLusiSlits("SIM:SLIT", name="sim_slits")
    slits(3, 5)
    assert slits() == (3, 5)


def test_slit_subscriptions(fake_slits):
    logger.debug("test_slit_subscriptions")
    slits = fake_slits
    # Subscribe a pseudo callback
    cb = Mock()
    slits.xwidth.subscribe(cb, run=False)
    # Change the aperture size
    slits.xwidth.readback.sim_put(40.0)
    assert cb.called


@pytest.mark.timeout(10)
def test_slit_staging(fake_slits):
    logger.debug("test_slit_staging")
    slits = fake_slits
    # Check the starting location
    slits.xwidth.readback.sim_put(2.5)
    slits.ywidth.readback.sim_put(2.5)
    # Stage the slits to record the values
    slits.stage()
    # Check that unstage places everything back
    slits.xwidth.setpoint.sim_put(1.5)
    slits.ywidth.setpoint.sim_put(1.5)

    def x_done(*args, **kwargs):
        slits.xwidth.done.sim_put(0)
        slits.xwidth.done.sim_put(1)

    def y_done(*args, **kwargs):
        slits.ywidth.done.sim_put(0)
        slits.ywidth.done.sim_put(1)

    slits.xwidth.setpoint.subscribe(x_done)
    slits.ywidth.setpoint.subscribe(y_done)

    slits.unstage()
    assert slits.xwidth.setpoint.get() == 2.5
    assert slits.ywidth.setpoint.get() == 2.5


def test_beckhoffslits_dmov(fake_beckhoff_slits):
    logger.debug("test_beckhoffslits_dmov")
    sl = fake_beckhoff_slits

    def set_all(dmov):
        sl.done_top.sim_put(dmov)
        sl.done_bottom.sim_put(dmov)
        sl.done_north.sim_put(dmov)
        sl.done_south.sim_put(dmov)

    set_all(False)
    assert not sl.done_all.get()
    set_all(True)
    assert sl.done_all.get()
    sl.done_top.sim_put(False)
    assert not sl.done_all.get()


def test_sl2k4_slits(fake_sl2k4_slits):
    logger.debug("test_sl2k4_slits")
    sl = fake_sl2k4_slits

    def set_all(dmov):
        sl.done_top.sim_put(dmov)
        sl.done_bottom.sim_put(dmov)
        sl.done_north.sim_put(dmov)
        sl.done_south.sim_put(dmov)

    set_all(False)
    assert not sl.done_all.get()
    set_all(True)
    assert sl.done_all.get()
    sl.done_top.sim_put(False)
    assert not sl.done_all.get()

    assert sl.md is not None


@pytest.mark.timeout(5)
def test_slits_disconnected():
    LusiSlits("TST:JAWS:", name="Test Slits")
    BeckhoffSlits("TST:BK", name="test_slits")
    TwinCATMRESlits("TST:MRE", name="test_mre_slits")


def test_twincat_mre_slits_pvs():
    slits = TwinCATMRESlits("SL1K3:SCATTER", name="sl1k3")
    assert slits.top.plc.err_code.pvname == "SL1K3:SCATTER:MMS:TOP:nErrorId_RBV"
    assert slits.south.readback.pvname == "SL1K3:SCATTER:MMS:SOUTH.RBV"
    assert slits.xwidth.setpoint.setpoint_pvname == "SL1K3:SCATTER:XWID_REQ"
    # The older-library class keeps its PLC sub-device path.
    old = BeckhoffSlits("SL1K3:SCATTER", name="old")
    assert old.top.plc.err_code.pvname == "SL1K3:SCATTER:MMS:TOP:PLC:nErrorId_RBV"


@pytest.mark.parametrize("cls", [TwinCATMRESlits, TwinCATMREPowerSlits])
def test_twincat_mre_slit_positioner_queues_go(cls):
    """Actuating a slit axis queues the GO of the parent slits, which is a GroupDevice (no parent reference)."""
    sl = make_fake_device(cls)("TST:BK", name="fake_bk_slits")
    assert sl.xwidth.parent is None
    sl.exec_queue.put(0)
    sl.exec_move.sim_put(0)
    sl.xwidth.actuate.put(1)
    assert sl.exec_queue.get() == 1
    deadline = time.monotonic() + 3
    while sl.exec_move.get() != 1 and time.monotonic() < deadline:
        time.sleep(0.05)
    assert sl.exec_move.get() == 1


@pytest.mark.parametrize("cls", [BeckhoffSlits, PowerSlits])
def test_legacy_slits_keep_beckhoff_slit_positioner(cls):
    """The older-library slits keep the unchanged BeckhoffSlitPositioner."""
    for axis in ("xwidth", "ywidth", "xcenter", "ycenter"):
        assert getattr(cls, axis).cls is BeckhoffSlitPositioner


def test_twincat_mre_slits_dmov():
    FakeMRESlits = make_fake_device(TwinCATMRESlits)
    sl = FakeMRESlits("TST:MRE", name="fake_mre_slits")
    for done in (sl.done_top, sl.done_bottom, sl.done_north, sl.done_south):
        done.sim_put(True)
    assert sl.done_all.get()
    sl.done_north.sim_put(False)
    assert not sl.done_all.get()


def test_twincat_mre_power_slits_pvs():
    slits = TwinCATMREPowerSlits("SL1K0:POWER", name="sl1k0")
    assert slits.top.plc.err_code.pvname == "SL1K0:POWER:MMS:TOP:nErrorId_RBV"
    assert slits.flow_switch.flow_ok.pvname == "SL1K0:POWER:FSW:FLOW_OK_RBV"
    old = PowerSlits("SL1K0:POWER", name="old")
    assert old.top.plc.err_code.pvname == "SL1K0:POWER:MMS:TOP:PLC:nErrorId_RBV"


def test_twincat_mre_power_slits_rtd_pvs():
    expected = [
        "TOP:RTD:01",
        "TOP:RTD:02",
        "BOTTOM:RTD:01",
        "BOTTOM:RTD:02",
        "NORTH:RTD:01",
        "NORTH:RTD:02",
        "SOUTH:RTD:01",
        "SOUTH:RTD:02",
    ]
    slits = TwinCATMREPowerSlits("SL1K0:POWER", name="sl1k0")
    for i, suffix in enumerate(expected, start=1):
        rtd = getattr(slits.rtds, f"rtd{i}")
        assert rtd.temperature.pvname == f"SL1K0:POWER:{suffix}:TEMP_RBV"
        assert rtd.sensor_connected.pvname == f"SL1K0:POWER:{suffix}:CONN_RBV"
        assert rtd.error.pvname == f"SL1K0:POWER:{suffix}:ERR_RBV"


def test_power_slits_rtds_unchanged():
    """The older-library PowerSlits keep their eight RTD placeholders."""
    slits = PowerSlits("SL1K0:POWER", name="old")
    for i in range(1, 9):
        rtd = getattr(slits.rtds, f"rtd{i}")
        assert type(rtd) is RTD
        assert rtd.prefix == f"SL1K0:POWER:RTD:{i:02d}"
