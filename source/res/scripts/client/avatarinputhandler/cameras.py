# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/AvatarInputHandler/cameras.py
# Compiled at: 2014-02-03 08:26:32
import BigWorld, Math, ResMgr, Keys
import math
from AvatarInputHandler import mathUtils

class ImpulseReason:
    MY_SHOT = 0
    ME_HIT = 1
    OTHER_SHOT = 2
    SPLASH = 3
    COLLISION = 4
    VEHICLE_EXPLOSION = 5
    PROJECTILE_HIT = 6


class ICamera(object):

    def create(self, **args):
        pass

    def destroy(self):
        pass

    def enable(self, **args):
        pass

    def disable(self):
        pass

    def restoreDefaultsState(self):
        pass

    def getUserConfigValue(self, name):
        pass

    def setUserConfigValue(self, name, value):
        pass

    def update(self):
        pass

    def autoUpdate(self):
        pass

    def applyImpulse(self, position, impulse, reason=ImpulseReason.ME_HIT):
        pass

    def applyDistantImpulse(self, position, impulseValue, reason=ImpulseReason.ME_HIT):
        pass

    def getReasonsAffectCameraDirectly(self):
        pass


class FreeCamera:
    camera = property(lambda self: self.__cam)

    def __init__(self):
        self.__cam = BigWorld.FreeCamera()

    def create(self):
        pass

    def destroy(self):
        self.__cam = None
        return

    def enable(self, camMat=None):
        if camMat is not None:
            self.__cam.set(camMat)
        BigWorld.camera(self.__cam)
        return

    def disable(self):
        BigWorld.camera(None)
        return

    def setWorldMatrix(self, matrix):
        matrix = Math.Matrix(matrix)
        matrix.invert()
        self.__cam.set(matrix)

    def getWorldMatrix(self):
        return Math.Matrix(self.__cam.invViewMatrix)

    def handleKey(self, event):
        return self.__cam.handleKeyEvent(event)

    def handleMouse(self, dx, dy, dz):
        return self.__cam.handleMouseEvent(BigWorld.MouseEvent(dx, dy, dz, (0, 0)))


def readBool(dataSec, name, defaultVal):
    return defaultVal if dataSec is None else dataSec.readBool(name, defaultVal)


def readFloat(dataSec, name, minVal, maxVal, defaultVal):
    if dataSec is None:
        return defaultVal
    else:
        value = dataSec.readFloat(name, defaultVal)
        value = mathUtils.clamp(minVal, maxVal, value)
        return value


def readVec2(dataSec, name, minVal, maxVal, defaultVal):
    if dataSec is None:
        return Math.Vector2(defaultVal)
    else:
        value = dataSec.readVector2(name, Math.Vector2(defaultVal))
        for i in xrange(2):
            value[i] = mathUtils.clamp(minVal[i], maxVal[i], value[i])

        return value


def readVec3(dataSec, name, minVal, maxVal, defaultVal):
    if dataSec is None:
        return Math.Vector3(defaultVal)
    else:
        value = dataSec.readVector3(name, Math.Vector3(defaultVal))
        for i in xrange(3):
            value[i] = mathUtils.clamp(minVal[i], maxVal[i], value[i])

        return value


def getScreenAspectRatio():
    if BigWorld.isVideoWindowed():
        size = BigWorld.screenSize()
        return size[0] / size[1]
    else:
        return BigWorld.getFullScreenAspectRatio()


def getProjectionMatrix():
    proj = BigWorld.projection()
    aspect = getScreenAspectRatio()
    result = Math.Matrix()
    result.perspectiveProjection(proj.fov, aspect, proj.nearPlane, proj.farPlane)
    return result


def getViewProjectionMatrix():
    result = Math.Matrix(BigWorld.camera().matrix)
    result.postMultiply(getProjectionMatrix())
    return result


def isPointOnScreen(point):
    if point.lengthSquared == 0.0:
        return False
    posInClip = Math.Vector4(point.x, point.y, point.z, 1)
    posInClip = getViewProjectionMatrix().applyV4Point(posInClip)
    return posInClip.w != 0 and -1 <= posInClip.x / posInClip.w <= 1 and (True if -1 <= posInClip.y / posInClip.w <= 1 else False)


def projectPoint(point):
    posInClip = Math.Vector4(point.x, point.y, point.z, 1)
    posInClip = getViewProjectionMatrix().applyV4Point(posInClip)
    if posInClip.w != 0:
        posInClip = posInClip.scale(1 / posInClip.w)
    return posInClip


def getWorldRayAndPoint(x, y):
    fov = BigWorld.projection().fov
    near = BigWorld.projection().nearPlane
    aspect = getScreenAspectRatio()
    yLength = near * math.tan(fov * 0.5)
    xLength = yLength * aspect
    point = Math.Vector3(xLength * x, yLength * y, near)
    inv = Math.Matrix(BigWorld.camera().invViewMatrix)
    ray = inv.applyVector(point)
    wPoint = inv.applyPoint(point)
    return (ray, wPoint)


def getAimMatrix(x, y, fov=None):
    if fov is None:
        fov = BigWorld.projection().fov
    near = BigWorld.projection().nearPlane
    aspect = getScreenAspectRatio()
    yLength = near * math.tan(fov * 0.5)
    xLength = yLength * aspect
    result = mathUtils.createRotationMatrix(Math.Vector3(math.atan2(xLength * x, near), math.atan2(yLength * y, near), 0))
    return result


class FovExtended(object):
    __instance = None
    TO_HORIZONTAL_THRESHOLD = 3.0 / 2.0 + 0.001
    BIG_ASPECT_THRESHOLD = 11.0 / 3

    @staticmethod
    def clampFov(fov):
        return mathUtils.clamp(0.017, 3.12, fov)

    @staticmethod
    def verticalFov(horizontalFovValue):
        return horizontalFovValue / getScreenAspectRatio()

    @staticmethod
    def horizontalFov(verticalFovValue):
        return verticalFovValue * getScreenAspectRatio()

    @staticmethod
    def instance():
        if FovExtended.__instance is None:
            FovExtended.__instance = FovExtended()
        return FovExtended.__instance

    def _fixHorizontalFov(self, fix):
        self.__isHorizontalFovFixed = fix
        self.setFovByMultiplier(self.__multiplier)

    isHorizontalFovFixed = property(lambda self: self.__isHorizontalFovFixed, _fixHorizontalFov)

    def __setDefaultVerticalFov(self, fov):
        self.__defaultVerticalFov = fov
        self.setFovByMultiplier(self.__multiplier)

    defaultVerticalFov = property(lambda self: self.__defaultVerticalFov, __setDefaultVerticalFov)

    def __setDefaultHorizontalFov(self, fov):
        self.__defaultHorizontalFov = fov
        self.setFovByMultiplier(self.__multiplier)

    defaultHorizontalFov = property(lambda self: self.__defaultHorizontalFov, __setDefaultHorizontalFov)

    def __init__(self):
        self.__isHorizontalFovFixed = getScreenAspectRatio() > FovExtended.TO_HORIZONTAL_THRESHOLD
        dataSec = ResMgr.openSection('gui/avatar_input_handler.xml')
        fovSection = dataSec['fovCommon']
        if fovSection is not None:
            horizontalDeg = fovSection.readFloat('horizontalFov', 90)
            horizontalDegBig = fovSection.readFloat('horizontalFovBigAspect', 180)
            verticalDeg = fovSection.readFloat('verticalFov', 60)
            self.__defaultVerticalFov = FovExtended.clampFov(math.radians(verticalDeg))
            self.__defaultHorizontalFov = FovExtended.clampFov(math.radians(horizontalDeg))
            self.__defaultHorizontalFovBig = mathUtils.clamp(0.17, math.pi * 2, math.radians(horizontalDegBig))
        else:
            self.__defaultVerticalFov = math.radians(60.0)
            self.__defaultHorizontalFov = self.__defaultVerticalFov * 3.0 / 2.0
            self.__defaultHorizontalFovBig = self.__defaultHorizontalFov * 2
        self.__multiplier = 1.0
        from gui import g_guiResetters
        g_guiResetters.add(self.__onRecreateDevice)
        return

    def resetFov(self):
        self.setFovByMultiplier(1.0)

    def setFovByMultiplier(self, multiplier):
        self.__multiplier = multiplier
        defaultFov = self.__defaultVerticalFov
        if self.__isHorizontalFovFixed:
            horizontalFov = self.__defaultHorizontalFov
            if getScreenAspectRatio() >= FovExtended.BIG_ASPECT_THRESHOLD:
                horizontalFov = self.__defaultHorizontalFovBig
            else:
                defaultFov = FovExtended.verticalFov(horizontalFov)
        BigWorld.projection().fov = FovExtended.clampFov(defaultFov * self.__multiplier)

    def __onRecreateDevice(self):
        self.isHorizontalFovFixed = getScreenAspectRatio() > FovExtended.TO_HORIZONTAL_THRESHOLD
        self.setFovByMultiplier(self.__multiplier)


def _clampPoint2DInBox2D(bottomLeft, upperRight, point):
    retPoint = Math.Vector2(0, 0)
    retPoint[0] = max(bottomLeft[0], point[0])
    retPoint[0] = min(retPoint[0], upperRight[0])
    retPoint[1] = max(bottomLeft[1], point[1])
    retPoint[1] = min(retPoint[1], upperRight[1])
    return retPoint


def _vec3fFromYawPitch(yaw, pitch):
    cosPitch = math.cos(+pitch)
    sinPitch = math.sin(-pitch)
    cosYaw = math.cos(yaw)
    sinYaw = math.sin(yaw)
    return Math.Vector3(cosPitch * sinYaw, sinPitch, cosPitch * cosYaw)