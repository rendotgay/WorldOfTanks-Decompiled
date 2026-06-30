# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/framework/entities/abstract/PopoverManagerMeta.py
# Compiled at: 2014-01-14 10:44:31
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class PopoverManagerMeta(DAAPIModule):

    def requestShowPopover(self, alias, inXcoordinate, inYcoordinate):
        self._printOverrideError('requestShowPopover')

    def requestHidePopover(self):
        self._printOverrideError('requestHidePopover')