# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/profile/ProfileTechniquePage.py
# Compiled at: 2013-12-11 11:13:59
from gui.Scaleform.daapi.view.lobby.profile.ProfileTechnique import ProfileTechnique
from gui.Scaleform.daapi.view.meta.ProfileTechniquePageMeta import ProfileTechniquePageMeta
from gui.Scaleform.locale.PROFILE import PROFILE
from gui.shared.ItemsCache import g_itemsCache
from helpers.i18n import makeString

class ProfileTechniquePage(ProfileTechnique, ProfileTechniquePageMeta):

    def __init__(self, *args):
        ProfileTechnique.__init__(self, *args)
        ProfileTechniquePageMeta.__init__(self)
        self.__isInHangarSelected = False

    def _sendAccountData(self, targetData, accountDossier):
        if self.__isInHangarSelected:
            vehList = self._getTechniqueListVehicles(targetData, True)
        else:
            vehList = self._getTechniqueListVehicles(targetData, False)
        self.as_responseDossierS(self._battlesType, vehList)

    def _populate(self):
        if self._selectedData is not None:
            intVehCD = int(self._selectedData.get('itemCD'))
            accountDossier = g_itemsCache.items.getAccountDossier(None)
            if intVehCD in accountDossier.getTotalStats().getVehicles():
                self._battlesType = PROFILE.PROFILE_DROPDOWN_LABELS_ALL
            elif intVehCD in accountDossier.getTeam7x7Stats().getVehicles():
                self._battlesType = PROFILE.PROFILE_DROPDOWN_LABELS_TEAM
        self.as_setSelectedVehicleIntCDS(int(self._selectedData.get('itemCD')) if self._selectedData else -1)
        super(ProfileTechniquePage, self)._populate()
        self.as_setInitDataS({'hangarVehiclesLabel': makeString(PROFILE.SECTION_TECHNIQUE_WINDOW_HANGARVEHICLESLABEL),
         'isInHangarSelected': self.__isInHangarSelected})
        return

    def setIsInHangarSelected(self, value):
        self.__isInHangarSelected = value
        self.invokeUpdate()

    def requestData(self, data):
        self._receiveVehicleDossier(data.vehicleId, None)
        return