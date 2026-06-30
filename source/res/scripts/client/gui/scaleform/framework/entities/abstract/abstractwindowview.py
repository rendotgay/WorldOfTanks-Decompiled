# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/framework/entities/abstract/AbstractWindowView.py
# Compiled at: 2013-12-18 09:16:28
from gui.Scaleform.framework.entities.abstract.WindowViewMeta import WindowViewMeta
from gui.Scaleform.framework.entities.abstract.WrapperViewMeta import WrapperViewMeta

class AbstractWindowView(WrapperViewMeta, WindowViewMeta):

    def __init__(self):
        super(AbstractWindowView, self).__init__()