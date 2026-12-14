from ophyd.device import Component as Cpt
from ophyd.device import Device
from ophyd.signal import EpicsSignal, EpicsSignalRO

from .signal import MultiDerivedSignal, MultiDerivedSignalRO
from .type_hints import SignalToValue


def _calc_locked(mds: MultiDerivedSignal, items: SignalToValue) -> bool:
    """
    State_SP is locked if puts are disabled (DISP != 0) or record
    processing is disabled (DISA == DISV).
    """
    disp = items[mds.parent.request_state_disp]
    disa = items[mds.parent.request_state_disa]
    disv = items[mds.parent.request_state_disv]
    return bool(disp) or (disa == disv)


class BeckhoffECAT(Device):
    """
    Beckhoff Terminal with PVs to control ethercat state with FB_ECATepcis
    function block.
    """

    state = Cpt(EpicsSignal, ":eDevState_RBV")
    request_state = Cpt(EpicsSignal, ":eReqState")
    cmd_request_state = Cpt(EpicsSignal, ":bCmdReqState")
    ecat_error = Cpt(EpicsSignal, ":bError")
    ecat_error_message = Cpt(EpicsSignal, ":sErrorMessage", string=True)
    device_description = Cpt(EpicsSignal, ":sDESC", string=True)


class BeckhoffECATIOC(Device):
    """
    Beckhoff Terminal State machine control with PVs from IOC
    """

    state = Cpt(EpicsSignal, ":State_RBV")
    request_state = Cpt(EpicsSignal, ":State_SP")

    request_state_disp = Cpt(EpicsSignalRO, ":State_SP.DISP", kind="omitted")
    request_state_disa = Cpt(EpicsSignalRO, ":State_SP.DISA", kind="omitted")
    request_state_disv = Cpt(EpicsSignalRO, ":State_SP.DISV", kind="omitted")

    locked = Cpt(
        MultiDerivedSignalRO,
        attrs=["request_state_disp", "request_state_disa", "request_state_disv"],
        calculate_on_get=_calc_locked,
        kind="normal",
        doc="True if State_SP puts or processing are disabled.",
    )
