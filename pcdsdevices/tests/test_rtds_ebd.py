from ..rtds_ebd import RTDSX0ThreeStage, RTDSX0ThreeStageMal


def test_rtdsx0_three_stage_mal_pvs():
    rtds = RTDSX0ThreeStageMal("RTDSX0:EBD", name="rtds")
    assert rtds.mmsx.readback.pvname == "RTDSX0:EBD:MMS:X.RBV"
    assert rtds.mmsy.plc.err_code.pvname == "RTDSX0:EBD:MMS:Y:nErrorId_RBV"
    assert rtds.mmsz.setpoint.pvname == "RTDSX0:EBD:MMS:Z.VAL"
    assert rtds.open_limit.pvname == "RTDSX0:EBD:MMS:Y.HLS"
    old = RTDSX0ThreeStage("RTDSX0:EBD", name="old")
    assert old.mmsy.plc.err_code.pvname == "RTDSX0:EBD:MMS:Y:PLC:nErrorId_RBV"
