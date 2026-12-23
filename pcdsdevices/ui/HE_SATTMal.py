from pcdsdevices.ui.HE_SATT import HeSattGUI


class HeSattMalGUI(HeSattGUI):
    """
    The HE_SATT screen with the expert page for the new motion library.

    The expert page differs in the velocity PVs and the class behind the
    axis buttons.
    """

    # PyDM passes the macros only when the signature names them.
    def __init__(self, parent=None, macros=None, **kwargs):
        super().__init__(parent=parent, macros=macros, **kwargs)
        self.ui.PyDMRelatedDisplayButton.filenames = ["HE_SATTMal_expert.ui"]


# This file also holds the imported HeSattGUI, so tell PyDM which one to open.
intelclass = HeSattMalGUI
