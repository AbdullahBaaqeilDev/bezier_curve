from cubic_bezier import CubicBezier


class Renderer:
    def __init__(self) -> None:
        pass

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
        self.drawMainPoints()

    def drawAllInfo(self) -> None:

        self.draw_velocity()
        self.draw_acceleration()
        self.draw_jolt()

        self.drawTangent()
        self.drawNormal()
        self.drawCurvature()
        
        self.drawBoundingBox()
