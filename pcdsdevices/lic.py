from ophyd import Component as Cpt

from .device import GroupDevice
from .device import UpdateComponent as UpCpt
from .epics_motor import BeckhoffAxisNoOffset
from .interface import BaseInterface, LightpathInOutCptMixin
from .pmps import TwinCATMalStatePMPS, TwinCATStatePMPS
from .twincat_motor import TwinCATMREAxis


class LICMirror(TwinCATStatePMPS):
    """
    Standard TwinCATStatePMPS motion.

    The LICMirror does not block beam while at a mirror state.
    This is because it has a hole in the middle of the mirror for the
    x-ray beam to travel through.

    This class also defines the state count as 4 (OUT and 3 targets)
    to limit the number of config PVs we connect to.
    """

    _transmission = {
        "MIRROR1": 1,
        "MIRROR2": 1,
    }
    config = UpCpt(state_count=4)


class LaserInCoupling(BaseInterface, GroupDevice, LightpathInOutCptMixin):
    """
    Device to bring the optical laser to the sample via mirrors.
    """

    tab_component_names = True

    lightpath_cpts = ["mirror"]
    _icon = "fa.dot-circle-o"

    mirror = Cpt(LICMirror, ":MMS:STATE", kind="hinted", doc="Control of the mirror via saved positions.")
    y_motor = Cpt(BeckhoffAxisNoOffset, ":MMS", kind="normal", doc="Direct control of the mirror motor.")


class LICMirrorMal(TwinCATMalStatePMPS):
    """
    Controls the laser in-coupling mirror states on the new motion library.

    The ``lcls-twincat-motion-abstraction`` counterpart of `LICMirror`: 4
    states (OUT and 3 targets), no motion parameters per state, and the PLC
    state table names its one motor ``Y`` with a 3-digit state index
    (``:MMS:STATE:Y:001``). The mirror states pass the beam, as in `LICMirror`.
    """

    _transmission = {
        "MIRROR1": 1,
        "MIRROR2": 1,
    }
    config = UpCpt(state_count=4, motor_tokens=("Y",), index_digits=3)


class LaserInCouplingMal(LaserInCoupling):
    """
    Laser in-coupling on the new motion library.

    Same device as `LaserInCoupling` for a PLC running
    ``lcls-twincat-motion-abstraction``: the mirror states use the new format
    and the mirror motor is a `TwinCATMREAxis`. Use `LaserInCoupling` for PLCs
    still on the older motion library.
    """

    mirror = Cpt(LICMirrorMal, ":MMS:STATE", kind="hinted", doc="Control of the mirror via saved positions.")
    y_motor = Cpt(TwinCATMREAxis, ":MMS", kind="normal", doc="Direct control of the mirror motor.")
