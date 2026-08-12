import pygame, sys
from debug import debug
from cubic_bezier import CubicBezier
from drag_handler import DragHandler
from settings import *


class BezierCurve:
    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption(f"Bezier Curve - 00/FPS")
        self.get_ticks_last_frame = 0

        self.info_profile_index = 0
        self.info_profiles = (
            ["vel", "acc", "jol"],
            ["nor", "tan"],
            ["box", "cur"],
            ["vel", "acc", "jol", "nor", "tan", "box", "cur"],
        )

        self.curve = CubicBezier(
            p0=(50, 450),
            p1=(100, 300),
            p3=(300, 300),
            p2=(400, 450),
        )

        self.curve.update_drawing_resolution(128)

        self.drag_handler = DragHandler(self.curve.points, select_dist=10, cell_size=16)
        self.drag_handler.bind_event("Move", self.curve.update_selected_point_pos)

    @property
    def dt(self) -> float:
        current_time = pygame.time.get_ticks()
        deltaTime = (current_time - self.get_ticks_last_frame) / 1000
        self.get_ticks_last_frame = current_time
        return deltaTime

    @property
    def fps(self) -> float:
        return 1 / (self.dt + 1e-8)

    def run(self) -> None:
        while True:
            keys = pygame.key.get_pressed()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEWHEEL:
                    self.drag_handler.update_cell_size(event.y / abs(event.y))

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RIGHT:
                        self.curve.next_point()

                    if event.key == pygame.K_LEFT:
                        self.curve.previous_point()

                    if event.key == pygame.K_SPACE:
                        if self.info_profile_index >= len(self.info_profiles) - 1:
                            self.info_profile_index = 0
                        else:
                            self.info_profile_index += 1

            if keys[pygame.K_LSHIFT]:
                if keys[pygame.K_RIGHT]:
                    self.curve.next_point()

                if keys[pygame.K_LEFT]:
                    self.curve.previous_point()

            self.screen.fill(BACKGROUND_COLOR)
            self.drag_handler.draw_grid(self.screen)

            self.curve.draw_endpoints()
            self.curve.draw_control_points()
            self.curve.draw_curve()
            self.curve.draw_info_by_name(self.info_profiles[self.info_profile_index])

            debug(
                f"stopPoint: {self.curve.stop_at_index}/{self.curve.drawing_resolution}"
            )
            debug(f"cellSize: {self.drag_handler.cell_size}px", y=20)
            # debug(f"gridSize: ~{WINDOW_WIDTH / self.drag_handler.cell_size}", y = 40)

            self.drag_handler.update_selected_object()

            pygame.display.set_caption(f"Bezier Curve - {round(self.fps, 2)}/FPS")
            pygame.display.update()


if __name__ == "__main__":
    BezierCurve().run()
