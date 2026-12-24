import logging

import pytest
from ophyd.sim import make_fake_device

from ..atm import TM1L2, ArrivalTimeMonitor, TM1L2Mal

logger = logging.getLogger(__name__)


@pytest.mark.timeout(5)
def test_atm_disconnected():
    logger.debug("test_atm_disconnected")
    ArrivalTimeMonitor("TST:ATM", name="tst")


def test_tm1l2_mal_states():
    names = ["OUT"] + [f"TARGET{num}" for num in range(1, 7)]
    target = make_fake_device(TM1L2Mal)("TM1L2:ATM", name="fake_tm1l2").target
    target.state.sim_set_enum_strs(["Unknown"] + names)
    target._late_state_init(enum_strs=["Unknown"] + names)
    target.state.sim_put(1)
    assert target.removed
    target.state.sim_put(7)
    assert target.position == "TARGET6"
    assert target.inserted


def test_tm1l2_old_library_pvs_unchanged():
    atm = TM1L2("TM1L2:ATM", name="tm1l2")
    assert atm.target.config.state07.state_name.pvname == "TM1L2:ATM:MMS:STATE:07:NAME_RBV"
    assert atm.y_motor.plc.err_code.pvname == "TM1L2:ATM:MMS:Y:PLC:nErrorId_RBV"
