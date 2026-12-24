import logging

import pytest
from ophyd.sim import make_fake_device

from ..atm import ArrivalTimeMonitor, TM1K2Mal, TM2K2Mal

logger = logging.getLogger(__name__)


@pytest.mark.timeout(5)
def test_atm_disconnected():
    logger.debug("test_atm_disconnected")
    ArrivalTimeMonitor("TST:ATM", name="tst")


@pytest.mark.parametrize("cls,prefix,targets", [(TM1K2Mal, "TM1K2:ATM", 8), (TM2K2Mal, "TM2K2:ATM", 6)])
def test_rix_atm_mal(cls, prefix, targets):
    atm = cls(prefix, name="atm")
    last = getattr(atm.target.config, f"state{targets + 1:02}")
    assert last.state_name.pvname == f"{prefix}:MMS:STATE:Y:{targets + 1:03}:NAME_RBV"
    assert not hasattr(atm.target.config, f"state{targets + 2:02}")
    assert atm.y_motor.plc.err_code.pvname == f"{prefix}:MMS:Y:nErrorId_RBV"
    assert atm.x_motor.plc.err_code.pvname == f"{prefix}:MMS:X:nErrorId_RBV"
    assert atm.flow_meter.flow_val.pvname == f"{prefix}:FWM:VAL_RBV"

    names = ["OUT"] + [f"TARGET{num}" for num in range(1, targets + 1)]
    target = make_fake_device(cls)(prefix, name="fake_atm").target
    target.state.sim_set_enum_strs(["Unknown"] + names)
    target._late_state_init(enum_strs=["Unknown"] + names)
    target.state.sim_put(1)
    assert target.removed
    target.state.sim_put(targets + 1)
    assert target.position == f"TARGET{targets}"
    assert target.inserted
