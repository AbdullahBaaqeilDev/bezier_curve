import pygame
import pygame.gfxdraw
from pygame.math import Vector2
import numpy as np
import curve
from curve import *
from drag_handler import EventInfo
from debug import debug
from settings import *


class CubicBezier:

    def __init__(self, p0: Vector2|tuple, p1: Vector2|tuple, p2: Vector2|tuple, p3: Vector2|tuple) -> None:
        
        self.window = pygame.display.get_surface()

        self.p0 = Vector2(p0)
        self.p1 = Vector2(p1)
        self.p2 = Vector2(p2)
        self.p3 = Vector2(p3)
        self.points: list[Vector2] = [self.p0, self.p1, self.p2, self.p3]

        self.drawingPoints: list[Vector2] = []
        self.drawing_resolution: int = 10
        self.stop_at_index = self.drawing_resolution

        self.updateDrawingPoints()

    def getPoint(self, t: float) -> Vector2:

        return (1 - t) ** 3 * self.p0 + 3 * (1 - t) ** 2 * t * self.p1 + 3 * (1 - t) * t ** 2 * self.p2 + t ** 3 * self.p3

    def getPointDeCasteliausAlgorithm(self, t: float) -> Vector2:
        
        a = lerp(self.p0, self.p1, t)
        b = lerp(self.p1, self.p2, t)
        c = lerp(self.p0, self.p3, t)

        d = lerp(a, b, t)
        e = lerp(b, c, t)

        return lerp(d, e, t)

    def getPointBernsteinPolynomialForm(self, t: float) -> Vector2:

        return \
            (1 - t)*((1 - t)*((1 - t)*self.p0 +t*self.p1) +\
            t*((1 - t)*self.p1 + t*self.p2)) +\
            t*((1 - t)*((1 - t)*self.p1 + t*self.p2) +\
            t*((1 - t)*self.p2 + t*self.p3))
    
    def derivative(p0: Vector2, p1: Vector2, p2: Vector2, p3: Vector2, t: float) -> Vector2:

        return 3 * (1 - t) ** 2 * (p1 - p0) + 6 * (1 - t) * t * (p2 - p1) + 3 * t ** 2 * (p3 - p2)

    def next_point(self, amount: int = 1) -> None:

        if self.stop_at_index + amount > self.drawing_resolution:
            self.stop_at_index = 0

        self.stop_at_index = self.stop_at_index + amount

    def previous_point(self, amount: int = 1) -> None:

        if self.stop_at_index - amount < 0:
            self.stop_at_index = self.drawing_resolution

        self.stop_at_index = self.stop_at_index - amount

    def getLastDisplayedPoint(self) -> Vector2:

        return self.drawingPoints[:self.stop_at_index][-1]

    def getLastDisplayedT(self) -> float:
        
        return (1 / self.drawing_resolution) * (self.stop_at_index - 1)

    def getVelocity(self) -> Vector2:
        
        p0, p1, p2, p3 = self.points
        t = self.getLastDisplayedT()

        p0Vel = p0 * (-3 * (t ** 2) + 6 * t - 3)
        p1Vel = p1 * (9 * (t ** 2) - 12 * t + 3)
        p2Vel = p2 * (-9 * (t ** 2) + 6 * t)
        p3Vel = p3 * (3 * (t ** 2))

        return p0Vel + p1Vel + p2Vel + p3Vel

    def getAcceleration(self) -> Vector2:
        
        p0, p1, p2, p3 = self.points
        t = self.getLastDisplayedT()

        p0Acc = p0 * (-6 * t + 6)
        p1Acc = p1 * (18 * t - 12)
        p2Acc = p2 * (-18 * t + 6)
        p3Acc = p3 * (6 * t)
        
        return p0Acc + p1Acc + p2Acc + p3Acc

    def getJolt(self) -> Vector2:
        
        p0, p1, p2, p3 = self.points

        p0Jol = -6 * p0
        p1Jol = 18 * p1
        p2Jol = -18 * p2
        p3Jol = 6 * p3

        return p0Jol + p1Jol + p2Jol + p3Jol
    
    def getTangent(self) -> Vector2:

        v = self.getVelocity()

        if not v:
            return Vector2(0, 0)
        
        return v.normalize()
    
    def getNormal(self) -> Vector2:

        tangent = self.getTangent()
        return Vector2(tangent.y, -tangent.x)

    def getCurvature(self) -> float:

        v = self.getVelocity()
        a = self.getAcceleration()

        denominator = abs((v.x ** 2 + v.y ** 2) ** 0.5) ** 3
    
        if denominator == 0:
            return 0

        # the cross product is also known as determine (det)
        k = Vector2.cross(v, a) / denominator

        return k
    
    def getBoundingBox(self) -> pygame.Rect:

        p0, p1, p2, p3 = self.points

        def solveQuadratic(a: float|int, b: float|int, c: float|int) -> list[float|None]:

            if a == 0:
                if b != 0:
                    return [-c / b]
                return []

            discriminant = b**2 - 4*a*c

            # if the discriminant > 0 that means there are two real solutions
            if discriminant > 0:
                
                discriminantSqrt = discriminant**0.5
                positiveCase = (-b + discriminantSqrt) / (2*a)
                negativeCase = (-b - discriminantSqrt) / (2*a)
                return [positiveCase, negativeCase]
            # if the discriminant = 0 that means there is only one real solutions
            elif discriminant == 0:
                
                return [-b / (2*a)]
            # if the discriminant < 0 that means there is no real solutions
            else:

                return []

        def findExtrema() -> list[Vector2]:

            def findRootsX() -> list:

                a = 3 * (-p0.x + 3*p1.x - 3*p2.x + p3.x)
                b = 6 * (p0.x - 2*p1.x + p2.x)
                c = 3 * (p1.x - p0.x)

                return solveQuadratic(a, b, c)

            def findRootsY() -> list:

                a = 3 * (-p0.y + 3*p1.y - 3*p2.y + p3.y)
                b = 6 * (p0.y - 2*p1.y + p2.y)
                c = 3 * (p1.y - p0.y)

                return solveQuadratic(a, b, c)

            extrema = []

            for t in findRootsX() + findRootsY():
                if 0 <= t <= 1:

                    extrema.append(CubicBezier.getPoint(p0, p1, p2, p3, t))
            
            return extrema

        points = [p0, p3] + findExtrema()
            
        minX = min(point.x for point in points)
        maxX = max(point.x for point in points)
        minY = min(point.y for point in points)
        maxY = max(point.y for point in points)
        
        return pygame.Rect(minX, minY, maxX - minX, maxY - minY)

    def draw_velocity(self) -> None:
        
        if self.stop_at_index >= 2:

            v = self.getVelocity()
            lastPoint = self.getLastDisplayedPoint()
            scaledVel = Vector2(v.x / WINDOW_WIDTH, v.y / WINDOW_HEIGHT)

            if not v:
                return

            pygame.draw.aaline(
                self.window,
                VELCOITY_COLOR,
                lastPoint,
                lastPoint + scaledVel * INFO_LENGTH_SCALER
            )

    def draw_acceleration(self) -> None:
        
        if self.stop_at_index >= 2:

            a = self.getAcceleration()
            lastPoint = self.getLastDisplayedPoint()
            scaledAcc = Vector2(a.x / WINDOW_WIDTH, a.y / WINDOW_HEIGHT)

            pygame.draw.aaline(
                self.window,
                ACCELERATION_COLOR,
                lastPoint,
                lastPoint + scaledAcc * INFO_LENGTH_SCALER
            )

    def draw_jolt(self) -> None:
        
        if self.stop_at_index >= 2:

            j = self.getJolt()
            lastPoint = self.getLastDisplayedPoint()
            scaledJ = Vector2(j.x / WINDOW_WIDTH, j.y / WINDOW_HEIGHT)

            pygame.draw.aaline(
                self.window,
                JOLT_COLOR,
                lastPoint,
                lastPoint + scaledJ * INFO_LENGTH_SCALER
            )

    def drawTangent(self) -> None:

        if self.stop_at_index >= 2:
            
            tan = self.getTangent()
            lastPoint = self.getLastDisplayedPoint()

            pygame.draw.aaline(
                self.window,
                TANGENT_COLOR,
                lastPoint,
                lastPoint + (tan * INFO_LENGTH_SCALER),
            )

    def drawNormal(self) -> None:

        if self.stop_at_index >= 2:
            
            n = self.getNormal()
            lastPoint = self.getLastDisplayedPoint()

            pygame.draw.aaline(
                self.window,
                NORMAL_COLOR,
                lastPoint,
                lastPoint + (n * INFO_LENGTH_SCALER),
            )

    def drawCurvature(self) -> None:
        
        if self.stop_at_index >= 2:

            k = self.getCurvature()
            
            if k == 0:
                return
            
            n = self.getNormal()
            tangent = self.getTangent()
            radius = 1 / k
            lastPoint = self.getLastDisplayedPoint()

            if radius < 0:
                radius = abs(radius)
                n = n * -1

            centerPoint = lastPoint + (n * radius) if radius > 0 else lastPoint + (n.rotate(-180) * radius)

            if radius <= 1000:

                pygame.gfxdraw.aacircle(
                    self.window,
                    int(centerPoint.x),
                    int(centerPoint.y),
                    int(radius),
                    CURVE_COLOR,
                )
            elif radius >= 20000:

                startPos = tangent * -Vector2(WINDOW_SIZE).magnitude()
                endPos = tangent * Vector2(WINDOW_SIZE).magnitude()

                pygame.draw.aaline(
                    self.window,
                    CURVE_COLOR,
                    lastPoint + startPos,
                    lastPoint + endPos
                )
            else:

                pygame.gfxdraw.circle(
                    self.window,
                    int(centerPoint.x),
                    int(centerPoint.y),
                    int(radius),
                    CURVE_COLOR,
                )
    
    def drawBoundingBox(self) -> None:

        pygame.draw.rect(
            self.window,
            CURVE_COLOR,
            self.getBoundingBox(),
            INFO_LINE_WIDTH
        )

    def draw_curve(self) -> None:

        if self.stop_at_index >= 2:
            curve.drawCurveFromPoints(self.window, self.drawingPoints[:self.stop_at_index])

    def drawConnectionPoints(self) -> None:

        for p in self.drawingPoints[:self.stop_at_index]:
            curve.drawPoint(self.window, p, POINT_RADIUS_2, CONNECTION_POINTS_COLOR)
    
    def draw_endpoints(self) -> None:

        for p in [self.points[0], self.points[-1]]:

            debug(self.points.index(p), int(p.x - POINT_RADIUS_1 / 2), int(p.y - POINT_RADIUS_1 / 2) - 20)
            curve.drawPoint(self.window, p, POINT_RADIUS_1, ENDPOINTS_COLOR, True)
    
    def draw_control_points(self) -> None:

        for p in self.points[1:-1]:

            debug(self.points.index(p), int(p.x - POINT_RADIUS_1 / 2), int(p.y - POINT_RADIUS_1 / 2) - 20)
            curve.drawPoint(self.window, p, POINT_RADIUS_1, CONTROL_POINTS_COLOR, False)

    def drawAllPoints(self) -> None:
        
        self.draw_curve()
        self.drawConnectionPoints()

    def drawAllInfo(self) -> None:

        self.draw_velocity()
        self.draw_acceleration()
        self.draw_jolt()

        self.drawTangent()
        self.drawNormal()
        self.drawCurvature()
        
        self.drawBoundingBox()

    def updateDrawingPoints(self) -> None:
        
        self.drawingPoints.clear()
        for t in np.linspace(0, 1, self.drawing_resolution):
            self.drawingPoints.append(self.getPointBernsteinPolynomialForm(t))

    def update_drawing_resolution(self, resolution: int) -> None:
        
        self.drawing_resolution = resolution
        self.stop_at_index = resolution
        self.updateDrawingPoints()
    
    def update_selected_point_pos(self, eventInfo: EventInfo) -> None:
        
        self.points[eventInfo.index] = Vector2(eventInfo.x, eventInfo.y)
        self.p0, self.p1, self.p2, self.p3 = self.points
        self.updateDrawingPoints()