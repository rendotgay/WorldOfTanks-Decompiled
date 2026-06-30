# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/managers/PopoverManager.py
# Compiled at: 2014-01-22 05:58:21
from debug_utils import LOG_ERROR, LOG_DEBUG
from gui.Scaleform.framework import ViewTypes, g_entitiesFactories, AppRef
from gui.Scaleform.framework.entities.abstract.PopoverManagerMeta import PopoverManagerMeta
from gui.Scaleform.framework.managers.containers import POP_UP_CRITERIA
from gui.shared.events import ShowWindowEvent, HidePopoverEvent

class PopoverManager(PopoverManagerMeta, AppRef):

    def __init__(self):
        super(PopoverManager, self).__init__()

    def requestShowPopover(self, alias, inXcoordinate, inYcoordinate):
        self.fireEvent(g_entitiesFactories.makeShowPopoverEvent(alias, {'inXcoordinate': inXcoordinate,
         'inYcoordinate': inYcoordinate}))

    def requestHidePopover(self):
        self.fireEvent(HidePopoverEvent(HidePopoverEvent.HIDE_POPOVER))

    def destroy(self):
        super(PopoverManager, self).destroy()