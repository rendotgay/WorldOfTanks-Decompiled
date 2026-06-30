# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/IconPriceDialogMeta.py
# Compiled at: 2013-11-06 10:33:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class IconPriceDialogMeta(DAAPIModule):

    def as_setMessagePriceS(self, price, defPrice, currency, actionPrice):
        return self.flashObject.as_setMessagePrice(price, defPrice, currency, actionPrice) if self._isDAAPIInited() else None

    def as_setPriceLabelS(self, label):
        return self.flashObject.as_setPriceLabel(label) if self._isDAAPIInited() else None

    def as_setOperationAllowedS(self, isAllowed):
        return self.flashObject.as_setOperationAllowed(isAllowed) if self._isDAAPIInited() else None