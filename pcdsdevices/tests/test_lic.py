import logging

import pytest
from ophyd.sim import make_fake_device

from ..lic import LaserInCoupling, LaserInCouplingMal

logger = logging.getLogger(__name__)


@pytest.mark.timeout(5)
def test_lic_disconnected():
    logger.debug("test_lic_disconnected")
    LaserInCoupling("TST:WFS", name="tst")


def test_lic_mal_transmission():
    names = ["Unknown", "OUT", "MIRROR1", "MIRROR2", "TARGET"]
    mirror = make_fake_device(LaserInCouplingMal)("TST:LIC", name="lic").mirror
    mirror.state.sim_set_enum_strs(names)
    mirror._late_state_init(enum_strs=names)
    # The mirrors pass the beam, the target blocks it
    for index, transmission in ((1, 1), (2, 1), (3, 1), (4, 0)):
        mirror.state.sim_put(index)
        assert mirror.transmission == transmission
