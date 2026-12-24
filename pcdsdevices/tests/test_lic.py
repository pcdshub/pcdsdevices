import logging

import pytest
from ophyd.sim import make_fake_device

from ..lic import LaserInCoupling, LaserInCouplingMal

logger = logging.getLogger(__name__)


@pytest.mark.timeout(5)
def test_lic_disconnected():
    logger.debug("test_lic_disconnected")
    LaserInCoupling("TST:WFS", name="tst")


def test_lic_mal_pvs():
    lic = LaserInCouplingMal("LI2K2:K2A", name="lic")
    assert lic.mirror.config.state04.state_name.pvname == "LI2K2:K2A:MMS:STATE:Y:004:NAME_RBV"
    assert lic.y_motor.plc.err_code.pvname == "LI2K2:K2A:MMS:nErrorId_RBV"


def test_lic_mal_transmission():
    names = ["Unknown", "OUT", "MIRROR1", "MIRROR2", "TARGET"]
    mirror = make_fake_device(LaserInCouplingMal)("LI2K2:K2A", name="fake_lic").mirror
    mirror.state.sim_set_enum_strs(names)
    mirror._late_state_init(enum_strs=names)
    assert [mirror.check_transmission(state) for state in names[1:]] == [1, 1, 1, 0]
