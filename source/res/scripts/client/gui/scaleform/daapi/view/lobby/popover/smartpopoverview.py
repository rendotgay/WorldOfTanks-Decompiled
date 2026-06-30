# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/popover/SmartPopOverView.py
# Compiled at: 2014-01-14 10:44:31
from gui.Scaleform.daapi.view.meta.PopOverViewMeta import PopOverViewMeta
from gui.Scaleform.daapi.view.meta.SmartPopOverViewMeta import SmartPopOverViewMeta
from gui.Scaleform.framework.entities.abstract.AbstractPopOverView import AbstractPopOverView
from gui.shared.events import HidePopoverEvent

class SmartPopOverView(SmartPopOverViewMeta, AbstractPopOverView):

    def __init__(self):
        super(SmartPopOverView, self).__init__()
        self.__keyPointX = None
        self.__keyPointY = None
        return

    def _setKeyPoint(self, inX, inY):
        self.__keyPointX = inX
        self.__keyPointY = inY

    def _populate(self):
        super(SmartPopOverView, self)._populate()
        self.as_setPositionKeyPointS(self.__keyPointX, self.__keyPointY)