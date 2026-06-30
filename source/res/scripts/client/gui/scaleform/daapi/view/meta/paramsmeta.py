# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/ParamsMeta.py
# Compiled at: 2013-07-28 12:08:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class ParamsMeta(DAAPIModule):

    def as_setValuesS(self, args):
        return self.flashObject.as_setValues(args) if self._isDAAPIInited() else None

    def as_highlightParamsS(self, type):
        return self.flashObject.as_highlightParams(type) if self._isDAAPIInited() else None