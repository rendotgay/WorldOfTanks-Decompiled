# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/LoginPageMeta.py
# Compiled at: 2013-08-29 10:02:13
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class LoginPageMeta(DAAPIModule):

    def onLogin(self, user, password, host):
        self._printOverrideError('onLogin')

    def onRegister(self):
        self._printOverrideError('onRegister')

    def onRecovery(self):
        self._printOverrideError('onRecovery')

    def onSetRememberPassword(self, remember):
        self._printOverrideError('onSetRememberPassword')

    def onExitFromAutoLogin(self):
        self._printOverrideError('onExitFromAutoLogin')

    def doUpdate(self):
        self._printOverrideError('doUpdate')

    def isToken(self):
        self._printOverrideError('isToken')

    def resetToken(self):
        self._printOverrideError('resetToken')

    def onEscape(self):
        self._printOverrideError('onEscape')

    def isPwdInvalid(self, password):
        self._printOverrideError('isPwdInvalid')

    def isLoginInvalid(self, login):
        self._printOverrideError('isLoginInvalid')

    def as_setDefaultValuesS(self, loginName, pwd, rememberPwd, rememberPwdVisible, isIgrCredentialsReset, showRecoveryLink):
        return self.flashObject.as_setDefaultValues(loginName, pwd, rememberPwd, rememberPwdVisible, isIgrCredentialsReset, showRecoveryLink) if self._isDAAPIInited() else None

    def as_setErrorMessageS(self, msg, errorCode):
        return self.flashObject.as_setErrorMessage(msg, errorCode) if self._isDAAPIInited() else None

    def as_setServersListS(self, servers, selectedIdx):
        return self.flashObject.as_setServersList(servers, selectedIdx) if self._isDAAPIInited() else None

    def as_setVersionS(self, version):
        return self.flashObject.as_setVersion(version) if self._isDAAPIInited() else None

    def as_showWallpaperS(self, isShow, path):
        return self.flashObject.as_showWallpaper(isShow, path) if self._isDAAPIInited() else None

    def as_setCapsLockStateS(self, isActive):
        return self.flashObject.as_setCapsLockState(isActive) if self._isDAAPIInited() else None

    def as_cancelLoginQueueS(self):
        return self.flashObject.as_cancelLoginQueue() if self._isDAAPIInited() else None

    def as_doAutoLoginS(self):
        return self.flashObject.as_doAutoLogin() if self._isDAAPIInited() else None

    def as_enableS(self, enabled):
        return self.flashObject.as_enable(enabled) if self._isDAAPIInited() else None