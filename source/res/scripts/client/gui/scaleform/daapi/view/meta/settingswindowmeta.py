# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/SettingsWindowMeta.py
# Compiled at: 2013-12-17 03:40:39
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class SettingsWindowMeta(DAAPIModule):

    def applySettings(self, settings, isCloseWnd):
        self._printOverrideError('applySettings')

    def autodetectQuality(self):
        self._printOverrideError('autodetectQuality')

    def startVOIPTest(self, isVoiceTestStarted):
        self._printOverrideError('startVOIPTest')

    def updateCaptureDevices(self):
        self._printOverrideError('updateCaptureDevices')

    def onSettingsChange(self, controlID, controlVal):
        self._printOverrideError('onSettingsChange')

    def altVoicesPreview(self):
        self._printOverrideError('altVoicesPreview')

    def isSoundModeValid(self):
        self._printOverrideError('isSoundModeValid')

    def showWarningDialog(self, dialogID, settings, isCloseWnd):
        self._printOverrideError('showWarningDialog')

    def as_setDataS(self, settingsData):
        return self.flashObject.as_setData(settingsData) if self._isDAAPIInited() else None

    def as_setCaptureDevicesS(self, captureDeviceIdx, devicesData):
        return self.flashObject.as_setCaptureDevices(captureDeviceIdx, devicesData) if self._isDAAPIInited() else None

    def as_onVibroManagerConnectS(self, isConnect):
        return self.flashObject.as_onVibroManagerConnect(isConnect) if self._isDAAPIInited() else None

    def as_updateVideoSettingsS(self, videoSettings):
        return self.flashObject.as_updateVideoSettings(videoSettings) if self._isDAAPIInited() else None

    def as_confirmWarningDialogS(self, isOk, dialogID):
        return self.flashObject.as_confirmWarningDialog(isOk, dialogID) if self._isDAAPIInited() else None

    def as_ConfirmationOfApplicationS(self, isApplied):
        return self.flashObject.as_ConfirmationOfApplication(isApplied) if self._isDAAPIInited() else None