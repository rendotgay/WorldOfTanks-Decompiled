# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/account_helpers/ServerSettingsManager.py
# Compiled at: 2013-12-24 05:16:42
import BigWorld
import BattleReplay
import constants
from collections import namedtuple
from account_helpers.SettingsCache import g_settingsCache
from adisp import process, async
from debug_utils import LOG_ERROR, LOG_DEBUG
from gui.Scaleform.daapi.view.lobby.settings import constants as settings_constants
from gui.shared.utils import CONST_CONTAINER
from helpers import isPlayerAvatar

class SETTINGS_SECTIONS(CONST_CONTAINER):
    GAME = 'GAME'
    GAMEPLAY = 'GAMEPLAY'
    GRAPHICS = 'GRAPHICS'
    SOUND = 'SOUND'
    CONTROLS = 'CONTROLS'
    AIM_1 = 'AIM_1'
    AIM_2 = 'AIM_2'
    AIM_3 = 'AIM_3'
    MARKERS = 'MARKERS'
    CAROUSEL_FILTER = 'CAROUSEL_FILTER'
    GUI_START_BEHAVIOR = 'GUI_START_BEHAVIOR'
    EULA_VERSION = 'EULA_VERSION'


class ServerSettingsManager(object):
    __version = 6
    GAME = settings_constants.GAME
    GRAPHICS = settings_constants.GRAPHICS
    SOUND = settings_constants.SOUND
    CONTROLS = settings_constants.CONTROLS
    Section = namedtuple('Section', ['masks', 'offsets'])
    Offset = namedtuple('Offset', ['offset', 'mask'])
    SECTIONS = {SETTINGS_SECTIONS.GAME: Section(masks={GAME.ENABLE_OL_FILTER: 0,
                              GAME.ENABLE_SPAM_FILTER: 1,
                              GAME.INVITES_FROM_FRIENDS: 2,
                              GAME.STORE_RECEIVER_IN_BATTLE: 3,
                              GAME.PLAYERS_PANELS_SHOW_LEVELS: 4,
                              GAME.ENABLE_POSTMORTEM: 5,
                              GAME.DYNAMIC_CAMERA: 6,
                              GAME.ENABLE_POSTMORTEM_DELAY: 7,
                              GAME.ENABLE_SERVER_AIM: 8,
                              GAME.SHOW_VEHICLES_COUNTER: 9,
                              GAME.SNIPER_MODE_STABILIZATION: 13,
                              GAME.DISABLE_BATTLE_CHAT: 28}, offsets={GAME.REPLAY_ENABLED: Offset(14, 49152),
                              GAME.DATE_TIME_MESSAGE_INDEX: Offset(16, 983040),
                              GAME.MINIMAP_ALPHA: Offset(20, 267386880)}),
     SETTINGS_SECTIONS.GAMEPLAY: Section(masks={}, offsets={GAME.GAMEPLAY_MASK: Offset(0, 65535)}),
     SETTINGS_SECTIONS.GRAPHICS: Section(masks={GRAPHICS.FPS_PERFOMANCER: 0}, offsets={}),
     SETTINGS_SECTIONS.SOUND: Section(masks={}, offsets={SOUND.ALT_VOICES: Offset(0, 255)}),
     SETTINGS_SECTIONS.CONTROLS: Section(masks={CONTROLS.MOUSE_HORZ_INVERSION: 0,
                                  CONTROLS.MOUSE_VERT_INVERSION: 1,
                                  CONTROLS.BACK_DRAFT_INVERSION: 2}, offsets={}),
     SETTINGS_SECTIONS.AIM_1: Section(masks={}, offsets={'net': Offset(0, 255),
                               'netType': Offset(8, 65280),
                               'centralTag': Offset(16, 16711680),
                               'centralTagType': Offset(24, 4278190080L)}),
     SETTINGS_SECTIONS.AIM_2: Section(masks={}, offsets={'reloader': Offset(0, 255),
                               'condition': Offset(8, 65280),
                               'mixing': Offset(16, 16711680),
                               'mixingType': Offset(24, 4278190080L)}),
     SETTINGS_SECTIONS.AIM_3: Section(masks={}, offsets={'cassette': Offset(0, 255),
                               'gunTag': Offset(8, 65280),
                               'gunTagType': Offset(16, 16711680),
                               'reloaderTimer': Offset(24, 4278190080L)}),
     SETTINGS_SECTIONS.MARKERS: Section(masks={'markerBaseIcon': 0,
                                 'markerBaseLevel': 1,
                                 'markerBaseHpIndicator': 2,
                                 'markerBaseDamage': 3,
                                 'markerBaseVehicleName': 4,
                                 'markerBasePlayerName': 5,
                                 'markerAltIcon': 16,
                                 'markerAltLevel': 17,
                                 'markerAltHpIndicator': 18,
                                 'markerAltDamage': 19,
                                 'markerAltVehicleName': 20,
                                 'markerAltPlayerName': 21}, offsets={'markerBaseHp': Offset(8, 65280),
                                 'markerAltHp': Offset(24, 4278190080L)}),
     SETTINGS_SECTIONS.CAROUSEL_FILTER: Section(masks={'ready': 1,
                                         'nationIsNegative': 2,
                                         'tankTypeIsNegative': 3}, offsets={'nation': Offset(8, 65280),
                                         'tankType': Offset(16, 16711680)}),
     SETTINGS_SECTIONS.GUI_START_BEHAVIOR: Section(masks={'isFreeXPInfoDialogShowed': 0}, offsets={}),
     SETTINGS_SECTIONS.EULA_VERSION: Section(masks={}, offsets={'version': Offset(0, 4294967295L)})}
    AIM_MAPPING = {'net': 1,
     'netType': 1,
     'centralTag': 1,
     'centralTagType': 1,
     'reloader': 2,
     'condition': 2,
     'mixing': 2,
     'mixingType': 2,
     'cassette': 3,
     'gunTag': 3,
     'gunTagType': 3,
     'reloaderTimer': 3}

    def __init__(self, core):
        self._core = core

    @property
    def version(self):
        return self.__version

    @process
    def applySettings(self):
        if not BattleReplay.isPlaying():
            yield self._updateToVersion()
        enableBattleReplay = self._core.options.getSetting(self.GAME.REPLAY_ENABLED)
        enableBattleReplayValue = enableBattleReplay.get()
        BattleReplay.g_replayCtrl.enableAutoRecordingBattles(enableBattleReplayValue)
        enablePostMortem = self._core.options.getSetting(self.GAME.ENABLE_POSTMORTEM)
        enablePostMortemValue = enablePostMortem.get()
        from post_processing import g_postProcessing
        g_postProcessing.setSetting('mortem_post_effect', enablePostMortemValue)
        g_postProcessing.refresh()
        enablePostMortemDelay = self._core.options.getSetting(self.GAME.ENABLE_POSTMORTEM_DELAY)
        enablePostMortemDelayValue = enablePostMortemDelay.get()
        enablePostMortemDelay.setSystemValue(enablePostMortemDelayValue)
        enableDynamicCamera = self._core.options.getSetting(self.GAME.DYNAMIC_CAMERA)
        enableDynamicCameraValue = enableDynamicCamera.get()
        enableSniperStabilization = self._core.options.getSetting(self.GAME.SNIPER_MODE_STABILIZATION)
        enableSniperStabilizationValue = enableSniperStabilization.get()
        from AvatarInputHandler import AvatarInputHandler
        AvatarInputHandler.enableDynamicCamera(enableDynamicCameraValue, enableSniperStabilizationValue)
        from messenger.doc_loaders import user_prefs
        from messenger import g_settings as messenger_settings
        user_prefs.loadFromServer(messenger_settings)
        masks = self.SECTIONS[SETTINGS_SECTIONS.GRAPHICS].masks
        offsets = self.SECTIONS[SETTINGS_SECTIONS.GRAPHICS].offsets
        graphicSettingNames = masks.keys() + offsets.keys()
        for setting in graphicSettingNames:
            settingOption = self._core.options.getSetting(setting)
            settingValue = settingOption.get()
            settingOption.setSystemValue(settingValue)

        alternativeVoices = self._core.options.getSetting(self.SOUND.ALT_VOICES)
        alternativeVoicesValue = alternativeVoices.get()
        alternativeVoices.setSystemValue(alternativeVoicesValue)
        self._core.options.getSetting('keyboard').setSystemValue()
        if isPlayerAvatar():
            BigWorld.player().invRotationOnBackMovement = self._core.getSetting('backDraftInvert')

    def getGameSetting(self, key, default=None):
        return self._getSectionSettings(SETTINGS_SECTIONS.GAME, key, default)

    def setGameSettings(self, settings):
        self._setSectionSettings(SETTINGS_SECTIONS.GAME, settings)

    def getGameplaySetting(self, key, default=None):
        return self._getSectionSettings(SETTINGS_SECTIONS.GAMEPLAY, key, default)

    def setGameplaySettings(self, settings):
        self._setSectionSettings(SETTINGS_SECTIONS.GAMEPLAY, settings)

    def getGraphicsSetting(self, key, default=None):
        return self._getSectionSettings(SETTINGS_SECTIONS.GRAPHICS, key, default)

    def setGraphicsSettings(self, settings):
        self._setSectionSettings(SETTINGS_SECTIONS.GRAPHICS, settings)

    def getSoundSetting(self, key, default=None):
        return self._getSectionSettings(SETTINGS_SECTIONS.SOUND, key, default)

    def setSoundSettings(self, settings):
        self._setSectionSettings(SETTINGS_SECTIONS.SOUND, settings)

    def getControlsSetting(self, key, default=None):
        return self._getSectionSettings(SETTINGS_SECTIONS.CONTROLS, key, default)

    def setControlsSettings(self, settings):
        self._setSectionSettings(SETTINGS_SECTIONS.CONTROLS, settings)

    def getAimSetting(self, section, key, default=None):
        number = self.AIM_MAPPING[key]
        storageKey = 'AIM_%(section)s_%(number)d' % {'section': section.upper(),
         'number': number}
        settingsKey = 'AIM_%(number)d' % {'number': number}
        storedValue = g_settingsCache.getSectionSettings(storageKey, None)
        masks = self.SECTIONS[settingsKey].masks
        offsets = self.SECTIONS[settingsKey].offsets
        return self._extractValue(key, storedValue, default, masks, offsets) if storedValue is not None else default

    def _buildAimSettings(self, settings):
        settingToServer = {}
        for section, options in settings.iteritems():
            mapping = {}
            for key, value in options.iteritems():
                number = self.AIM_MAPPING[key]
                mapping.setdefault(number, {})[key] = value

            for number, value in mapping.iteritems():
                settingsKey = 'AIM_%(number)d' % {'number': number}
                storageKey = 'AIM_%(section)s_%(number)d' % {'section': section.upper(),
                 'number': number}
                storingValue = storedValue = g_settingsCache.getSetting(storageKey)
                masks = self.SECTIONS[settingsKey].masks
                offsets = self.SECTIONS[settingsKey].offsets
                storingValue = self._mapValues(value, storingValue, masks, offsets)
                if storedValue == storingValue:
                    continue
                settingToServer[storageKey] = storingValue

        return settingToServer

    def setAimSettings(self, settings):
        storingValue = self._buildAimSettings(settings)
        if not storingValue:
            return
        g_settingsCache.setSettings(storingValue)
        self.setVersion()
        self._core.onSettingsChanged(settings)

    def getMarkersSetting(self, section, key, default=None):
        storageKey = 'MARKERS_%(section)s' % {'section': section.upper()}
        storedValue = g_settingsCache.getSectionSettings(storageKey, None)
        masks = self.SECTIONS[SETTINGS_SECTIONS.MARKERS].masks
        offsets = self.SECTIONS[SETTINGS_SECTIONS.MARKERS].offsets
        return self._extractValue(key, storedValue, default, masks, offsets) if storedValue is not None else default

    def _buildMarkersSettings(self, settings):
        settingToServer = {}
        for section, options in settings.iteritems():
            storageKey = 'MARKERS_%(section)s' % {'section': section.upper()}
            storingValue = storedValue = g_settingsCache.getSetting(storageKey)
            masks = self.SECTIONS[SETTINGS_SECTIONS.MARKERS].masks
            offsets = self.SECTIONS[SETTINGS_SECTIONS.MARKERS].offsets
            storingValue = self._mapValues(options, storingValue, masks, offsets)
            if storedValue == storingValue:
                continue
            settingToServer[storageKey] = storingValue

        return settingToServer

    def setMarkersSettings(self, settings):
        storingValue = self._buildMarkersSettings(settings)
        if not storingValue:
            return
        g_settingsCache.setSettings(storingValue)
        self.setVersion()
        self._core.onSettingsChanged(settings)

    def setVersion(self):
        if g_settingsCache.getVersion() != self.__version:
            g_settingsCache.setVersion(self.__version)

    def getVersion(self):
        return g_settingsCache.getVersion()

    def setSettings(self, settings):
        g_settingsCache.setSettings(settings)
        self.setVersion()
        self._core.onSettingsChanged(settings)

    def getSetting(self, key, default=None):
        return g_settingsCache.getSetting(key, default)

    def getSection(self, section, defaults=None):
        result = {}
        defaults = defaults or {}
        masks = self.SECTIONS[section].masks
        offsets = self.SECTIONS[section].offsets
        for m in masks:
            default = defaults.get(m, None)
            result[m] = self._getSectionSettings(section, m, default)

        for o in offsets:
            default = defaults.get(o, None)
            result[o] = self._getSectionSettings(section, o, default)

        return result

    def setSection(self, section, settings):
        if section in self.SECTIONS:
            self._setSectionSettings(section, settings)

    def _getSectionSettings(self, section, key, default=None):
        storedValue = g_settingsCache.getSectionSettings(section, None)
        masks = self.SECTIONS[section].masks
        offsets = self.SECTIONS[section].offsets
        return self._extractValue(key, storedValue, default, masks, offsets) if storedValue is not None else default

    def _buildSectionSettings(self, section, settings):
        storedValue = g_settingsCache.getSectionSettings(section, None)
        storingValue = storedValue if storedValue is not None else 0
        masks = self.SECTIONS[section].masks
        offsets = self.SECTIONS[section].offsets
        return self._mapValues(settings, storingValue, masks, offsets)

    def _setSectionSettings(self, section, settings):
        storedValue = g_settingsCache.getSectionSettings(section, None)
        storingValue = self._buildSectionSettings(section, settings)
        if storedValue == storingValue:
            return
        else:
            LOG_DEBUG('Applying %s server settings: ' % section, settings)
            g_settingsCache.setSectionSettings(section, storingValue)
            self.setVersion()
            self._core.onSettingsChanged(settings)
            return

    def _extractValue(self, key, storedValue, default, masks, offsets):
        if key in masks:
            return storedValue >> masks[key] & 1
        elif key in offsets:
            return (storedValue & offsets[key].mask) >> offsets[key].offset
        else:
            LOG_ERROR('Trying to extract unsupported option: ', key)
            return default

    def _mapValues(self, settings, storingValue, masks, offsets):
        for key, value in settings.iteritems():
            if key in masks:
                storingValue &= ~(1 << masks[key])
                itemValue = int(value) << masks[key]
            elif key in offsets:
                storingValue &= ~offsets[key].mask
                itemValue = int(value) << offsets[key].offset
            else:
                LOG_ERROR('Trying to apply unsupported option: ', key, value)
                continue
            storingValue |= itemValue

        return storingValue

    @async
    @process
    def _updateToVersion(self, callback=None):
        currentVersion = g_settingsCache.getVersion()
        gameData = {}
        gameplayData = {}
        controlsData = {}
        aimData = {}
        markersData = {}
        keyboardData = {}
        clear = {}
        initialized = False
        processed = False
        if currentVersion < 1:
            gameData, gameplayData, controlsData, aimData, markersData, keyboardData = self._initializeDefaultSettings()
            initialized = True
        if currentVersion < 2 and not initialized:

            @async
            def wrapper(callback=None):
                BigWorld.player().intUserSettings.delIntSettings(range(1, 60), callback)

            yield wrapper()
            gameData, gameplayData, controlsData, aimData, markersData, keyboardData = self._initializeDefaultSettings()
            initialized = True
            processed = True
        if currentVersion < 3:
            if not initialized:
                aimData.update({'arcade': self._core.getSetting('arcade'),
                 'sniper': self._core.getSetting('sniper')})
            else:
                aimData['arcade']['reloaderTimer'] = 100
                aimData['sniper']['reloaderTimer'] = 100
                if not initialized:
                    gameData['horStabilizationSnp'] = self._core.getSetting('dynamicCamera')
        if currentVersion < 4 and not initialized:
            storedValue = g_settingsCache.getSectionSettings(SETTINGS_SECTIONS.GAME, 0)
            if storedValue & 128:
                gameData[self.GAME.REPLAY_ENABLED] = 2
            else:
                gameData[self.GAME.REPLAY_ENABLED] = 0
        if currentVersion < 5:
            gameData[self.GAME.ENABLE_POSTMORTEM_DELAY] = True
        if currentVersion < 6 and not initialized:
            storedValue = g_settingsCache.getSectionSettings(SETTINGS_SECTIONS.GAME, 0)
            maskOffset = 7168
            currentMask = (storedValue & maskOffset) >> 10
            import ArenaType
            newMask = currentMask | ArenaType.getVisibilityMask(ArenaType.getGameplayIDForName('nations'))
            gameplayData[self.GAME.GAMEPLAY_MASK] = newMask
            clear[SETTINGS_SECTIONS.GAME] = clear.get(SETTINGS_SECTIONS.GAME, 0) | maskOffset
        if not processed:
            yield lambda callback: callback(None)
        self._setSettingsSections(gameData, gameplayData, controlsData, aimData, markersData, keyboardData, clear)
        callback(self)
        return

    def _initializeDefaultSettings(self):
        LOG_DEBUG('Initializing server settings.')
        from AccountSettings import AccountSettings
        gameData = {self.GAME.DATE_TIME_MESSAGE_INDEX: 2,
         self.GAME.ENABLE_OL_FILTER: self._core.getSetting(self.GAME.ENABLE_OL_FILTER),
         self.GAME.ENABLE_SPAM_FILTER: self._core.getSetting(self.GAME.ENABLE_SPAM_FILTER),
         self.GAME.INVITES_FROM_FRIENDS: self._core.getSetting(self.GAME.INVITES_FROM_FRIENDS),
         self.GAME.STORE_RECEIVER_IN_BATTLE: self._core.getSetting(self.GAME.STORE_RECEIVER_IN_BATTLE),
         self.GAME.REPLAY_ENABLED: self._core.getSetting(self.GAME.REPLAY_ENABLED),
         self.GAME.ENABLE_SERVER_AIM: self._core.getSetting(self.GAME.ENABLE_SERVER_AIM),
         self.GAME.SHOW_VEHICLES_COUNTER: self._core.getSetting(self.GAME.SHOW_VEHICLES_COUNTER),
         self.GAME.MINIMAP_ALPHA: self._core.getSetting(self.GAME.MINIMAP_ALPHA),
         self.GAME.PLAYERS_PANELS_SHOW_LEVELS: self._core.getSetting(self.GAME.PLAYERS_PANELS_SHOW_LEVELS),
         self.GAME.GAMEPLAY_MASK: AccountSettings.getSettingsDefault('gameplayMask'),
         self.GAME.ENABLE_POSTMORTEM: self._core.getSetting(self.GAME.ENABLE_POSTMORTEM)}
        gameplayData = {self.GAME.GAMEPLAY_MASK: AccountSettings.getSettingsDefault('gameplayMask')}
        aimData = {'arcade': self._core.getSetting('arcade'),
         'sniper': self._core.getSetting('sniper')}
        markersData = {'enemy': self._core.options.getSetting('enemy').getDefaultValue(),
         'dead': self._core.options.getSetting('dead').getDefaultValue(),
         'ally': self._core.options.getSetting('ally').getDefaultValue()}
        controlsData = {self.CONTROLS.MOUSE_HORZ_INVERSION: self._core.getSetting(self.CONTROLS.MOUSE_HORZ_INVERSION),
         self.CONTROLS.MOUSE_VERT_INVERSION: self._core.getSetting(self.CONTROLS.MOUSE_VERT_INVERSION),
         self.CONTROLS.BACK_DRAFT_INVERSION: self._core.getSetting(self.CONTROLS.BACK_DRAFT_INVERSION)}
        keyboardData = self._core.options.getSetting('keyboard').getDefaultMapping()
        from gui import game_control
        if game_control.g_instance.igr.getRoomType() == constants.IGR_TYPE.NONE:
            import Settings
            from messenger import g_settings as messenger_settings
            section = Settings.g_instance.userPrefs
            if section.has_key(Settings.KEY_MESSENGER_PREFERENCES):
                subSec = section[Settings.KEY_MESSENGER_PREFERENCES]
                tags = subSec.keys()
                _userProps = {self.GAME.DATE_TIME_MESSAGE_INDEX: 'readInt',
                 self.GAME.ENABLE_OL_FILTER: 'readBool',
                 self.GAME.ENABLE_SPAM_FILTER: 'readBool',
                 self.GAME.INVITES_FROM_FRIENDS: 'readBool',
                 self.GAME.STORE_RECEIVER_IN_BATTLE: 'readBool'}
                for key, reader in _userProps.iteritems():
                    if key in tags:
                        gameData[key] = getattr(subSec, reader)(key)

            else:
                try:
                    value = section['replayPrefs'].readBool('enabled', None)
                    if value:
                        gameData[self.GAME.REPLAY_ENABLED] = 2
                    elif value is not None:
                        gameData[self.GAME.REPLAY_ENABLED] = 0
                except:
                    LOG_DEBUG('Replay preferences is not available.')

                gameData[self.GAME.ENABLE_SERVER_AIM] = AccountSettings.getSettings('useServerAim')
                gameData[self.GAME.SHOW_VEHICLES_COUNTER] = AccountSettings.getSettings('showVehiclesCounter')
                gameData[self.GAME.MINIMAP_ALPHA] = AccountSettings.getSettings('minimapAlpha')
                gameData[self.GAME.PLAYERS_PANELS_SHOW_LEVELS] = AccountSettings.getSettings('players_panel')['showLevels']
                gameData[self.GAME.GAMEPLAY_MASK] = AccountSettings.getSettings('gameplayMask')
                arcade = AccountSettings.getSettings('arcade')
                sniper = AccountSettings.getSettings('sniper')
                markersData = AccountSettings.getSettings('markers')
                aimData['arcade'] = self._core.options.getSetting('arcade').fromAccountSettings(arcade)
                aimData['sniper'] = self._core.options.getSetting('sniper').fromAccountSettings(sniper)
                from post_processing import g_postProcessing
                gameData[self.GAME.ENABLE_POSTMORTEM] = g_postProcessing.getSetting('mortem_post_effect')
                if section.has_key(Settings.KEY_CONTROL_MODE):
                    ds = section[Settings.KEY_CONTROL_MODE]
                    try:
                        controlsData[self.CONTROLS.MOUSE_HORZ_INVERSION] = ds['arcadeMode'].readBool('horzInvert', False)
                        controlsData[self.CONTROLS.MOUSE_VERT_INVERSION] = ds['arcadeMode'].readBool('vertInvert', False)
                        controlsData[self.CONTROLS.MOUSE_VERT_INVERSION] = ds['arcadeMode'].readBool('backDraftInvert', False)
                    except:
                        LOG_DEBUG('Controls preferences is not available.')

                else:
                    keyboardData = self._core.options.getSetting('keyboard').getCurrentMapping()
        return (gameData,
         gameplayData,
         controlsData,
         aimData,
         markersData,
         keyboardData)

    def _setSettingsSections(self, gameData, gameplayData, controlsData, aimData, markersData, keyboardData, clear=None):
        settings = {}
        if clear is None:
            clear = {}
        clearGame = clear.get(SETTINGS_SECTIONS.GAME, 0)
        if gameData or clearGame:
            settings[SETTINGS_SECTIONS.GAME] = self._buildSectionSettings(SETTINGS_SECTIONS.GAME, gameData) ^ clearGame
        clearGameplay = clear.get(SETTINGS_SECTIONS.GAMEPLAY, 0)
        if gameplayData or clearGameplay:
            settings[SETTINGS_SECTIONS.GAMEPLAY] = self._buildSectionSettings(SETTINGS_SECTIONS.GAMEPLAY, gameplayData) ^ clearGameplay
        clearControls = clear.get(SETTINGS_SECTIONS.CONTROLS, 0)
        if controlsData or clearControls:
            settings[SETTINGS_SECTIONS.CONTROLS] = self._buildSectionSettings(SETTINGS_SECTIONS.CONTROLS, controlsData) ^ clearControls
        if aimData:
            settings.update(self._buildAimSettings(aimData))
        if markersData:
            settings.update(self._buildMarkersSettings(markersData))
        if keyboardData:
            settings.update(keyboardData)
        if settings:
            self.setSettings(settings)
        return