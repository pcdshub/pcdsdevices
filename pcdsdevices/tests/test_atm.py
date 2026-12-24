import logging

import pytest
from ophyd.sim import make_fake_device

from ..atm import ArrivalTimeMonitor, TM1K2Mal, TM2K2Mal

logger = logging.getLogger(__name__)


@pytest.mark.timeout(5)
def test_atm_disconnected():
    logger.debug("test_atm_disconnected")
    ArrivalTimeMonitor("TST:ATM", name="tst")


@pytest.mark.parametrize("cls,num_targets", [(TM1K2Mal, 8), (TM2K2Mal, 6)])
def test_rix_atm_mal_states(cls, num_targets):
    target = make_fake_device(cls)("TST:ATM", name="atm").target
    names = ["Unknown", "OUT"] + [f"TARGET{num}" for num in range(1, num_targets + 1)]
    # One set of state settings for OUT and each target
    assert len(target.config.component_names) == len(names) - 1
    target.state.sim_set_enum_strs(names)
    target._late_state_init(enum_strs=names)
    target.state.sim_put(1)
    assert target.removed
    assert not target.inserted
    for index, name in enumerate(names[2:], start=2):
        target.state.sim_put(index)
        assert target.position == name
        assert target.inserted
        assert not target.removed
