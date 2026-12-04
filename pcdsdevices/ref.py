from ophyd import Component as Cpt

from .device import GroupDevice
from .device import UpdateComponent as UpCpt
from .epics_motor import BeckhoffAxis, EpicsMotorInterface
from .interface import BaseInterface, LightpathInOutCptMixin
from .pmps import TwinCATMalStatePMPS, TwinCATStatePMPS
from .signal import PytmcSignal
from .twincat_motor import TwinCATMREAxis


class ReflaserL2SIMirror(TwinCATStatePMPS):
    """
    Controls the reference laser's states.

    Defines the state count as 2 (OUT and IN) to limit the number of
    config PVs we connect to.
    """

    config = UpCpt(state_count=2)


class ReflaserL2SI(BaseInterface, GroupDevice, LightpathInOutCptMixin):
    """
    The L2SI design for the reference laser.

    The reference laser is an optical laser that is pointed down the beam
    path in lieu of the x-ray beam. This is useful for alignment purposes
    and to verify a through path from the reference laser to the sample
    chamber.
    """

    tab_component_names = True

    lightpath_cpts = ["mirror"]
    _icon = "fa.bullseye"

    shutdown = Cpt(PytmcSignal, ":LAS:SHUTDOWN", io="io", kind="hinted")
    las_pct = Cpt(PytmcSignal, ":LAS:PCT", io="io", kind="hinted")
    mirror = Cpt(ReflaserL2SIMirror, ":MMS:STATE", kind="hinted", doc="In/Out control of Reflaser Mirror")
    y_motor = Cpt(BeckhoffAxis, ":MMS", kind="normal", doc="Direct control of mirror motor.")
    pico1 = Cpt(EpicsMotorInterface, ":MCP:01", kind="config", doc="Laser alignment 01")
    pico2 = Cpt(EpicsMotorInterface, ":MCP:02", kind="config", doc="Laser alignment 02")
    pico3 = Cpt(EpicsMotorInterface, ":MCP:03", kind="config", doc="Laser alignment 03")
    pico4 = Cpt(EpicsMotorInterface, ":MCP:04", kind="config", doc="Laser alignment 04")


class ReflaserL2SIMirrorMal(TwinCATMalStatePMPS):
    """
    Controls the reference laser's states on the new motion library.

    The ``lcls-twincat-motion-abstraction`` counterpart of
    `ReflaserL2SIMirror`. The PLC state table names its one motor ``Y`` and
    pads the state index to 3 digits (``:MMS:STATE:Y:001``), and the states
    carry no motion parameters.
    """

    config = UpCpt(state_count=2, motor_tokens=("Y",), index_digits=3)


class ReflaserL2SIMal(ReflaserL2SI):
    """
    The L2SI reference laser on the new motion library.

    Same device as `ReflaserL2SI` for a PLC running
    ``lcls-twincat-motion-abstraction``: the mirror uses the new state format
    and the mirror motor is a `TwinCATMREAxis`, whose PLC PVs sit directly
    under ``:MMS`` instead of ``:MMS:PLC``. Use `ReflaserL2SI` for PLCs still
    on the older motion library.
    """

    mirror = Cpt(ReflaserL2SIMirrorMal, ":MMS:STATE", kind="hinted", doc="In/Out control of Reflaser Mirror")
    y_motor = Cpt(TwinCATMREAxis, ":MMS", kind="normal", doc="Direct control of mirror motor.")
