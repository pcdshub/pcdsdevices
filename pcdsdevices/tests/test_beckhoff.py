import pytest
from ophyd.sim import make_fake_device
from ophyd.utils import ReadOnlyError

from ..beckhoff import BeckhoffECATIOC


@pytest.fixture(scope="function")
def fake_ecat_ioc():
    cls = make_fake_device(BeckhoffECATIOC)
    dev = cls("TST:PLC:TERM", name="test_ecat_ioc")
    # Default: unlocked (puts enabled, DISA != DISV)
    dev.request_state_disp.sim_put(0)
    dev.request_state_disa.sim_put(0)
    dev.request_state_disv.sim_put(1)
    return dev


def set_fields(dev, disp, disa, disv):
    dev.request_state_disp.sim_put(disp)
    dev.request_state_disa.sim_put(disa)
    dev.request_state_disv.sim_put(disv)


@pytest.mark.parametrize(
    "disp, disa, disv, expected",
    [
        pytest.param(0, 0, 1, False, id="unlocked"),
        pytest.param(1, 0, 1, True, id="disp_set"),
        pytest.param(0, 1, 1, True, id="disa_eq_disv"),
        pytest.param(1, 1, 1, True, id="both"),
        pytest.param(0, 5, 3, False, id="disa_ne_disv"),
    ],
)
def test_locked(fake_ecat_ioc, disp, disa, disv, expected):
    set_fields(fake_ecat_ioc, disp, disa, disv)
    assert fake_ecat_ioc.locked.get() is expected


def test_locked_callback(fake_ecat_ioc):
    values = []
    fake_ecat_ioc.locked.subscribe(lambda value, **kwargs: values.append(value), run=False)

    fake_ecat_ioc.request_state_disp.sim_put(1)
    assert values[-1] is True

    fake_ecat_ioc.request_state_disp.sim_put(0)
    assert values[-1] is False

    fake_ecat_ioc.request_state_disa.sim_put(1)
    assert values[-1] is True


def test_locked_is_read_only(fake_ecat_ioc):
    with pytest.raises(ReadOnlyError):
        fake_ecat_ioc.locked.put(True)


def test_read_includes_locked(fake_ecat_ioc):
    reading = fake_ecat_ioc.read()
    assert "test_ecat_ioc_locked" in reading
    # Raw record fields are omitted from read()
    assert "test_ecat_ioc_request_state_disp" not in reading


@pytest.mark.timeout(5)
def test_ecat_ioc_disconnected():
    BeckhoffECATIOC("TST:PLC:TERM", name="test_ecat_ioc")
