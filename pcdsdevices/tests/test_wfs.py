import logging

import pytest
from ophyd.sim import make_fake_device

from ..wfs import WaveFrontSensorTarget, WaveFrontSensorTargetFDQMal, WaveFrontSensorTargetMal

logger = logging.getLogger(__name__)


@pytest.mark.timeout(5)
def test_wfs_disconnected():
    logger.debug("test_wfs_disconnected")
    WaveFrontSensorTarget("TST:WFS", name="tst")


def test_wfs_mal_pvs():
    wfs = WaveFrontSensorTargetMal("PF1K0:WFS", name="wfs")
    assert wfs.target.config.state06.state_name.pvname == "PF1K0:WFS:MMS:STATE:Y:006:NAME_RBV"
    assert wfs.y_motor.plc.err_code.pvname == "PF1K0:WFS:MMS:Y:nErrorId_RBV"
    assert wfs.z_motor.plc.err_code.pvname == "PF1K0:WFS:MMS:Z:nErrorId_RBV"
    old = WaveFrontSensorTarget("PF1K0:WFS", name="old")
    assert old.target.config.state06.state_name.pvname == "PF1K0:WFS:MMS:STATE:06:NAME_RBV"


def test_wfs_fdq_mal_flow_reading():
    wfs = make_fake_device(WaveFrontSensorTargetFDQMal)("TST:WFS", name="wfs")
    wfs.flow_meter.flow_val.sim_put(1.5)
    assert wfs.flow_meter.get_flow_rate == 1.5
    assert wfs.flow_meter.read()["wfs_flow_meter_flow_val"]["value"] == 1.5
    assert "flow_meter" in wfs.read_attrs
