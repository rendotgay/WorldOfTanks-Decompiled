# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/dossiers2/custom/builders.py
# Compiled at: 2013-10-08 14:36:34
import time
from constants import DOSSIER_TYPE
from dossiers2.common.DossierBuilder import DossierBuilder
from dossiers2.common.utils import getDossierVersion
from layouts import *
from updaters import *
getAccountDossierVersion = lambda dossierCompDescr: getDossierVersion(dossierCompDescr, '<' + VERSION_RECORD_FORMAT, ACCOUNT_DOSSIER_VERSION)
getVehicleDossierVersion = lambda dossierCompDescr: getDossierVersion(dossierCompDescr, '<' + VERSION_RECORD_FORMAT, VEHICLE_DOSSIER_VERSION)
getTankmanDossierVersion = lambda dossierCompDescr: getDossierVersion(dossierCompDescr, '<' + VERSION_RECORD_FORMAT, TANKMAN_DOSSIER_VERSION)

def _initializeNewDossier(dossierType, dossier):
    if dossierType == DOSSIER_TYPE.ACCOUNT:
        dossier['total']['creationTime'] = int(time.time())
    elif dossierType == DOSSIER_TYPE.VEHICLE:
        dossier['total']['creationTime'] = int(time.time())
    elif dossierType == DOSSIER_TYPE.TANKMAN:
        pass


getAccountDossierDescr = DossierBuilder(accountDossierLayout, VERSION_RECORD_FORMAT, BLOCK_SIZE_RECORD_FORMAT, ACCOUNT_DOSSIER_VERSION, accountVersionUpdaters, lambda d: _initializeNewDossier(DOSSIER_TYPE.ACCOUNT, d)).build
getVehicleDossierDescr = DossierBuilder(vehicleDossierLayout, VERSION_RECORD_FORMAT, BLOCK_SIZE_RECORD_FORMAT, VEHICLE_DOSSIER_VERSION, vehicleVersionUpdaters, lambda d: _initializeNewDossier(DOSSIER_TYPE.VEHICLE, d)).build
getTankmanDossierDescr = DossierBuilder(tmanDossierLayout, VERSION_RECORD_FORMAT, BLOCK_SIZE_RECORD_FORMAT, TANKMAN_DOSSIER_VERSION, tankmanVersionUpdaters, lambda d: _initializeNewDossier(DOSSIER_TYPE.TANKMAN, d)).build