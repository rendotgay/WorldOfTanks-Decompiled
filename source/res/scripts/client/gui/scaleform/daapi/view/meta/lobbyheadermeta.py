# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/LobbyHeaderMeta.py
# Compiled at: 2013-11-26 09:04:38
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class LobbyHeaderMeta(DAAPIModule):

    def menuItemClick(self, alias):
        self._printOverrideError('menuItemClick')

    def showLobbyMenu(self):
        self._printOverrideError('showLobbyMenu')

    def showExchangeWindow(self, initData):
        self._printOverrideError('showExchangeWindow')

    def showExchangeXPWindow(self, initData):
        self._printOverrideError('showExchangeXPWindow')

    def showPremiumDialog(self, event):
        self._printOverrideError('showPremiumDialog')

    def onPayment(self):
        self._printOverrideError('onPayment')

    def getServers(self):
        self._printOverrideError('getServers')

    def relogin(self, id):
        self._printOverrideError('relogin')

    def as_setScreenS(self, alias):
        return self.flashObject.as_setScreen(alias) if self._isDAAPIInited() else None

    def as_setPeripheryChangingS(self, isChanged):
        return self.flashObject.as_setPeripheryChanging(isChanged) if self._isDAAPIInited() else None

    def as_creditsResponseS(self, credits):
        return self.flashObject.as_creditsResponse(credits) if self._isDAAPIInited() else None

    def as_goldResponseS(self, gold):
        return self.flashObject.as_goldResponse(gold) if self._isDAAPIInited() else None

    def as_setWalletStatusS(self, walletStatus):
        return self.flashObject.as_setWalletStatus(walletStatus) if self._isDAAPIInited() else None

    def as_disableRoamingDDS(self, disable):
        return self.flashObject.as_disableRoamingDD(disable) if self._isDAAPIInited() else None

    def as_setFreeXPS(self, freeXP, useFreeXP):
        return self.flashObject.as_setFreeXP(freeXP, useFreeXP) if self._isDAAPIInited() else None

    def as_nameResponseS(self, fullName, name, clan, isTeamKiller, isClan):
        return self.flashObject.as_nameResponse(fullName, name, clan, isTeamKiller, isClan) if self._isDAAPIInited() else None

    def as_setClanEmblemS(self, tID):
        return self.flashObject.as_setClanEmblem(tID) if self._isDAAPIInited() else None

    def as_setProfileTypeS(self, premiumLabel):
        return self.flashObject.as_setProfileType(premiumLabel) if self._isDAAPIInited() else None

    def as_setPremiumParamsS(self, timeLabel, premiumLabel, isYear):
        return self.flashObject.as_setPremiumParams(timeLabel, premiumLabel, isYear) if self._isDAAPIInited() else None

    def as_setServerStatsS(self, data):
        return self.flashObject.as_setServerStats(data) if self._isDAAPIInited() else None

    def as_setServerInfoS(self, serverUserName, tooltipFullData):
        return self.flashObject.as_setServerInfo(serverUserName, tooltipFullData) if self._isDAAPIInited() else None

    def as_premiumResponseS(self, isPremiumAccount):
        return self.flashObject.as_premiumResponse(isPremiumAccount) if self._isDAAPIInited() else None

    def as_setTankNameS(self, name):
        return self.flashObject.as_setTankName(name) if self._isDAAPIInited() else None

    def as_setTankTypeS(self, type):
        return self.flashObject.as_setTankType(type) if self._isDAAPIInited() else None

    def as_setTankEliteS(self, isElite):
        return self.flashObject.as_setTankElite(isElite) if self._isDAAPIInited() else None

    def as_doDisableNavigationS(self):
        return self.flashObject.as_doDisableNavigation() if self._isDAAPIInited() else None