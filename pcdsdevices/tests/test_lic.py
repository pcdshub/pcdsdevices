import logging

import pytest
from ophyd.sim import make_fake_device

from ..lic import LaserInCoupling, LaserInCouplingMal

logger = logging.getLogger(__name__)


@pytest.mark.timeout(5)
def test_lic_disconnected():
    logger.debug("test_lic_disconnected")
    LaserInCoupling("TST:WFS", name="tst")


def test_lic_mal_mirror_states():
    names = ["Unknown", "OUT", "MIRROR1", "MIRROR2", "TARGET"]
    mirror = make_fake_device(LaserInCouplingMal)("TST:LIC", name="lic").mirror
    assert len(mirror.config.component_names) == len(names) - 1
    mirror.state.sim_set_enum_strs(names)
    mirror._late_state_init(enum_strs=names)
    mirror.state.sim_put(1)
    assert mirror.removed
    # The mirrors pass the beam, the target blocks it
    for index, transmission in ((2, 1), (3, 1), (4, 0)):
        mirror.state.sim_put(index)
        assert mirror.position == names[index]
        assert mirror.inserted
        assert mirror.transmission == transmission
