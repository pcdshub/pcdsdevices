from ophyd import Component as Cpt

from .analog_signals import FDQ
from .device import GroupDevice
from .device import UpdateComponent as UpCpt
from .digital_signals import J120K
from .epics_motor import BeckhoffAxisNoOffset
from .interface import BaseInterface, LightpathInOutCptMixin
from .pmps import TwinCATMalStatePMPS, TwinCATStatePMPS
from .sensors import TwinCATTempSensor
from .twincat_motor import TwinCATMREAxis


class WaveFrontSensorStates(TwinCATStatePMPS):
    """
    Controls the WFS (Wavefront Sensor)'s target states.

    Defines the state count as 6 (OUT and 5 targets) to limit the number of
    config PVs we connect to.
    """

    config = UpCpt(state_count=6)


class WaveFrontSensorTarget(BaseInterface, GroupDevice, LightpathInOutCptMixin):
    """
    An array of targets used to determine the beam's wavefront.

    Each target is a waveplate that results in a characteristic pattern
    on a downstream imager (PPM or XTES Imager) that can be used to determine
    information about the wavefront.

    """

    tab_component_names = True

    lightpath_cpts = ["target"]
    _icon = "fa.ellipsis-v"

    target = Cpt(
        WaveFrontSensorStates, ":MMS:STATE", kind="hinted", doc="Control of the diagnostic stack via saved positions."
    )
    y_motor = Cpt(BeckhoffAxisNoOffset, ":MMS:Y", kind="normal", doc="Direct control of the diagnostic stack motor.")
    z_motor = Cpt(BeckhoffAxisNoOffset, ":MMS:Z", kind="normal", doc="Z position of target stack for focus control.")

    thermocouple1 = Cpt(TwinCATTempSensor, ":STC:01", kind="normal", doc="First thermocouple.")
    thermocouple2 = Cpt(TwinCATTempSensor, ":STC:02", kind="normal", doc="Second thermocouple.")


class WaveFrontSensorTargetFDQ(WaveFrontSensorTarget):
    """
    An array of targets used to determine the beam's wavefront.

    With a Kenyence FDQ flow meter installed.
    """

    flow_meter = Cpt(FDQ, "", kind="normal", doc="Device that measures PCW Flow Rate.")


class WaveFrontSensorTargetCool(WaveFrontSensorTarget):
    """
    An array of targets used to determine the beam's wavefront.

    This array has a cooling indication switch.
    """

    flow_switch = Cpt(J120K, "", kind="normal", doc="Device that indicates nominal PCW Flow Rate.")


class WaveFrontSensorStatesMal(TwinCATMalStatePMPS):
    """
    Controls the WFS target states on the new motion library.

    The ``lcls-twincat-motion-abstraction`` counterpart of
    `WaveFrontSensorStates`: 6 states (OUT and 5 targets), no motion
    parameters per state, and the PLC state table names its one motor ``Y``
    with a 3-digit state index (``:MMS:STATE:Y:001``).
    """

    config = UpCpt(state_count=6, motor_tokens=("Y",), index_digits=3)


class WaveFrontSensorTargetMal(WaveFrontSensorTarget):
    """
    Wavefront sensor target array on the new motion library.

    Same device as `WaveFrontSensorTarget` for a PLC running
    ``lcls-twincat-motion-abstraction``: the target states use the new format
    and the Y and Z motors are `TwinCATMREAxis`. Use `WaveFrontSensorTarget`
    for PLCs still on the older motion library.
    """

    target = Cpt(
        WaveFrontSensorStatesMal,
        ":MMS:STATE",
        kind="hinted",
        doc="Control of the diagnostic stack via saved positions.",
    )
    y_motor = Cpt(TwinCATMREAxis, ":MMS:Y", kind="normal", doc="Direct control of the diagnostic stack motor.")
    z_motor = Cpt(TwinCATMREAxis, ":MMS:Z", kind="normal", doc="Z position of target stack for focus control.")


class WaveFrontSensorTargetCoolMal(WaveFrontSensorTargetMal):
    """
    `WaveFrontSensorTargetMal` with a cooling flow switch.

    The new motion library counterpart of `WaveFrontSensorTargetCool`, such as
    kfe PF1K0.
    """

    flow_switch = Cpt(J120K, "", kind="normal", doc="Device that indicates nominal PCW Flow Rate.")


class WaveFrontSensorTargetFDQMal(WaveFrontSensorTargetMal):
    """
    `WaveFrontSensorTargetMal` with a Keyence FDQ flow meter.

    The new motion library counterpart of `WaveFrontSensorTargetFDQ`, such as
    rix PF1K2.
    """

    flow_meter = Cpt(FDQ, "", kind="normal", doc="Device that measures PCW Flow Rate.")
