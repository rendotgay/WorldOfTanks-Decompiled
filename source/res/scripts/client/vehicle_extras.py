# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/vehicle_extras.py
# Compiled at: 2013-12-28 11:46:00
import BigWorld
import random
from AvatarInputHandler import ShakeReason
import items
import constants
from Vibroeffects.Controllers.ShootingController import ShootingController
from debug_utils import *
from helpers import i18n
from helpers.EntityExtra import EntityExtra
import BattleReplay

def reload():
    modNames = (reload.__module__,)
    from sys import modules
    import __builtin__
    for m in modNames:
        __builtin__.reload(modules[m])

    print 'vehicle_extras reloaded'


def _isAllowedToStart():
    replayCtrl = BattleReplay.g_replayCtrl
    return not (replayCtrl.isPlaying and replayCtrl.isTimeWarpInProgress)


class NoneExtra(EntityExtra):

    def _start(self, data, args):
        debug_utils.LOG_CODEPOINT_WARNING()
        self.stop(data)


import Math
from functools import partial
from helpers.EffectsList import EffectsListPlayer

class ShowShooting(EntityExtra):

    def _start(self, data, burstCount):
        if not _isAllowedToStart():
            return
        vehicle = data['entity']
        gunDescr = vehicle.typeDescriptor.gun
        stages, effects, _ = gunDescr['effects']
        data['_effectsListPlayer'] = EffectsListPlayer(effects, stages)
        data['_burst'] = (burstCount, gunDescr['burst'][1])
        data['_gunModel'] = vehicle.appearance.modelsDesc['gun']['model']
        self.__doShot(data)

    def _cleanup(self, data):
        if data.get('_effectsListPlayer') is not None:
            data['_effectsListPlayer'].stop()
        else:
            timerID = data.get('_timerID')
            if timerID is not None:
                BigWorld.cancelCallback(timerID)
                data['_timerID'] = None
            else:
                return

    def __doShot(self, data):
        data['_timerID'] = None
        try:
            vehicle = data['entity']
            if not vehicle.isAlive():
                self.stop(data)
                return
            burstCount, burstInterval = data['_burst']
            gunModel = data['_gunModel']
            effPlayer = data['_effectsListPlayer']
            effPlayer.stop()
            if burstCount == 1:
                effPlayer.play(gunModel, None, partial(self.stop, data))
            else:
                data['_burst'] = (burstCount - 1, burstInterval)
                data['_timerID'] = BigWorld.callback(burstInterval, partial(self.__doShot, data))
                effPlayer.play(gunModel)
                if data['entity'].isPlayer:
                    avatar = BigWorld.player()
                    avatar.getOwnVehicleShotDispersionAngle(avatar.gunRotator.turretRotationSpeed, 2)
            self.__doGroundWaveEffect(data, gunModel)
            self.__doRecoil(vehicle, gunModel)
            if vehicle.isPlayer:
                appearance = vehicle.appearance
                appearance.executeShootingVibrations(vehicle.typeDescriptor.shot['shell']['caliber'])
        except Exception:
            LOG_CURRENT_EXCEPTION()
            self.stop(data)

        return

    def __doRecoil(self, vehicle, gunModel):
        impulseDir = Math.Matrix(gunModel.matrix).applyVector(Math.Vector3(0, 0, -1))
        impulseValue = vehicle.typeDescriptor.gun['impulse']
        appearance = vehicle.appearance
        appearance.gunRecoil.recoil()
        appearance.receiveShotImpulse(impulseDir, impulseValue)
        if vehicle.isPlayer:
            node = gunModel.node('HP_gunFire')
            gunPos = Math.Matrix(node).translation
        else:
            gunPos = vehicle.position
        BigWorld.player().inputHandler.onVehicleShaken(vehicle, gunPos, impulseDir, vehicle.typeDescriptor.shot['shell']['caliber'], ShakeReason.OWN_SHOT)

    def __doGroundWaveEffect(self, data, gunModel):
        vehicle = data['entity']
        gunDescr = vehicle.typeDescriptor.gun
        if gunDescr['groundWave'] is None:
            return
        else:
            node = gunModel.node('HP_gunFire')
            gunMatr = Math.Matrix(node)
            gunPos = gunMatr.translation
            gunDir = gunMatr.applyVector((0, 0, 1))
            upVec = Math.Matrix(vehicle.matrix).applyVector(Math.Vector3(0, 1, 0))
            if upVec.y != 0:
                centerToGun = gunPos - vehicle.position
                centerToGunDist = centerToGun.length
                centerToGun.normalise()
                gunHeight = centerToGunDist * centerToGun.dot(upVec) / upVec.y
                gunPos.y -= gunHeight
            else:
                testRes = BigWorld.wg_collideSegment(BigWorld.player().spaceID, gunPos + Math.Vector3(0, 0.5, 0), gunPos - Math.Vector3(0, 1.5, 0), 128)
                if testRes is None:
                    return
                position = testRes[0]
                stages, effects, _ = gunDescr['groundWave']
                BigWorld.player().terrainEffects.addNew(position, effects, stages, None, dir=gunDir, surfaceMatKind=testRes[2], start=position + Math.Vector3(0, 0.5, 0), end=position - Math.Vector3(0, 0.5, 0))
                return


class DamageMarker(EntityExtra):

    def _readConfig(self, dataSection, containerName):
        self.deviceUserString = dataSection.readString('deviceUserString')
        if not self.deviceUserString:
            self._raiseWrongConfig('deviceUserString', containerName)
        else:
            self.deviceUserString = i18n.makeString(self.deviceUserString)
            soundSection = dataSection['sounds']
            self.sounds = {}
            for state in ('critical', 'destroyed', 'functional', 'fixed'):
                sound = soundSection.readString(state)
                if sound:
                    self.sounds[state] = sound


class TrackHealth(DamageMarker):

    def _readConfig(self, dataSection, containerName):
        DamageMarker._readConfig(self, dataSection, containerName)
        self.__isLeft = dataSection.readBool('isLeft')
        functionalCanMoveState = 'functionalCanMove'
        self.sounds[functionalCanMoveState] = dataSection.readString('sounds/' + functionalCanMoveState)

    def _start(self, data, args):
        data['entity'].appearance.addCrashedTrack(self.__isLeft)

    def _cleanup(self, data):
        data['entity'].appearance.delCrashedTrack(self.__isLeft)


class Fire(EntityExtra):
    _SIRENE_SOUND_NAME = '/tanks/tank_breakdown/fire_started_FX'

    def _readConfig(self, dataSection, containerName):
        self.sounds = {}
        startSound = dataSection.readString('sounds/fireStarted')
        if startSound:
            self.sounds['critical'] = startSound
            self.sounds['destroyed'] = startSound
        else:
            self._raiseWrongConfig('sounds/fireStarted', containerName)
        stopSound = dataSection.readString('sounds/fireStopped')
        if stopSound:
            self.sounds['fixed'] = stopSound
        else:
            self._raiseWrongConfig('sounds/fireStopped', containerName)

    def _start(self, data, args):
        data['_isStarted'] = False
        if not _isAllowedToStart():
            return
        else:
            vehicle = data['entity']
            isUnderwater = vehicle.appearance.isUnderwater
            data['wasUnderwater'] = isUnderwater
            if not isUnderwater:
                stages, effects, _ = random.choice(vehicle.typeDescriptor.type.effects['flaming'])
                effectListPlayer = EffectsListPlayer(effects, stages)
                data['_effectsPlayer'] = effectListPlayer
                effectListPlayer.play(vehicle.appearance.modelsDesc['hull']['model'], None, None, True)
            else:
                data['_isStarted'] = True
                sireneSound = data.get('sireneSound')
                if sireneSound is not None:
                    sireneSound.play()
                else:
                    data['sireneSound'] = vehicle.appearance.modelsDesc['hull']['model'].playSound(Fire._SIRENE_SOUND_NAME)
                vehicle.appearance.switchFireVibrations(True)
                return

    def _cleanup(self, data):
        if not data['_isStarted']:
            return
        else:
            vehicle = data['entity']
            vehicle.appearance.switchFireVibrations(False)
            sireneSound = data['sireneSound']
            if sireneSound is not None:
                sireneSound.stop()
                del data['sireneSound']
            if '_effectsPlayer' in data:
                effectsListPlayer = data['_effectsPlayer']
                if vehicle.health <= 0:
                    effectsListPlayer.stop()
                    return
                effectsListPlayer.keyOff()
            else:
                return

    def __stop(self, data):
        if '_effectsPlayer' in data:
            data['_effectsPlayer'].detachAllFrom(data)

    def checkUnderwater(self, data, vehicle, isVehicleUnderwater):
        wasUnderwater = data.get('wasUnderwater', False)
        if isVehicleUnderwater and not wasUnderwater:
            if '_effectsPlayer' in data:
                effectsListPlayer = data['_effectsPlayer']
                effectsListPlayer.stop()
                del data['_effectsPlayer']
        if not isVehicleUnderwater and wasUnderwater:
            stages, effects, _ = random.choice(vehicle.typeDescriptor.type.effects['flaming'])
            effectListPlayer = EffectsListPlayer(effects, stages)
            data['_effectsPlayer'] = effectListPlayer
            effectListPlayer.play(vehicle.appearance.modelsDesc['hull']['model'], None, None, True)
        else:
            data['wasUnderwater'] = isVehicleUnderwater
            return