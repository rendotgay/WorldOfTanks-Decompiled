# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/framework/entities/abstract/AbstractPopOverView.py
# Compiled at: 2014-01-14 10:44:31
from debug_utils import LOG_DEBUG
from gui.Scaleform.daapi.view.meta.PopOverViewMeta import PopOverViewMeta
from gui.Scaleform.framework.entities.abstract.WrapperViewMeta import WrapperViewMeta
from gui.shared.events import HidePopoverEvent

class AbstractPopOverView(WrapperViewMeta, PopOverViewMeta):

    def __init__(self):
        super(AbstractPopOverView, self).__init__()
        self.addListener(HidePopoverEvent.HIDE_POPOVER, self.__handlerHidePopover)

    def __handlerHidePopover(self, event):
        self.destroy()

    def _dispose(self):
        self.removeListener(HidePopoverEvent.HIDE_POPOVER, self.__handlerHidePopover)
        super(AbstractPopOverView, self)._dispose()