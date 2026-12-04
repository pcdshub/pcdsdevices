import logging

import pytest

from ..ref import ReflaserL2SI, ReflaserL2SIMal

logger = logging.getLogger(__name__)


@pytest.mark.timeout(5)
def test_ref_disconnected():
    logger.debug("test_ref_disconnected")
    ReflaserL2SI("TST:WFS", name="tst")


def test_ref_mal_pvs():
    logger.debug("test_ref_mal_pvs")
    ref = ReflaserL2SIMal("AL1K3:L2SI", name="al1k3")
    assert ref.mirror.config.state01.state_name.pvname == "AL1K3:L2SI:MMS:STATE:Y:001:NAME_RBV"
    assert ref.mirror.config.state02.state_name.pvname == "AL1K3:L2SI:MMS:STATE:Y:002:NAME_RBV"
    assert ref.mirror.arb_enable.pvname == "AL1K3:L2SI:MMS:STATE:PMPS:ARB:ENABLE_RBV"
    assert ref.y_motor.plc.err_code.pvname == "AL1K3:L2SI:MMS:nErrorId_RBV"


def test_ref_old_library_pvs_unchanged():
    logger.debug("test_ref_old_library_pvs_unchanged")
    ref = ReflaserL2SI("AL1K3:L2SI", name="al1k3")
    assert ref.mirror.config.state01.state_name.pvname == "AL1K3:L2SI:MMS:STATE:01:NAME_RBV"
    assert ref.y_motor.plc.err_code.pvname == "AL1K3:L2SI:MMS:PLC:nErrorId_RBV"
