import pygame
from pygame.math import Vector2
from math import floor, ceil
from typing import Callable
from settings import *


class NotEventError(Exception):
    def __init__(self, message: str = "Not an event") -> None:
        super().__init__(message)


class EventInfo:
    def __init__(self, x: float | int, y: float | int, index: int) -> None:
        self.x = x
        self.y = y
        self.index = index

    def __rper__(self) -> str:
        return f"<EventInfo x={self.x}, y={self.y}, index={self.index}>"


class DragHandler:
    def __init__(
        self,
        object_positions: tuple[Vector2],
        select_dist: float | int = 5,
        cell_size: int = 1,
    ) -> None:
        self.object_positions = object_positions
        self.select_dist = select_dist
        self.cell_size = cell_size

        self.selected_index: int = None

    def add_object_positions(self, *object_positions: tuple[Vector2]) -> None:
        for object_pos in object_positions:
            self.object_positions.append(object_pos)

    def remove_object_positions(self, *object_positions: tuple[Vector2]) -> None:
        for objectPos in object_positions:
            if objectPos in self.object_positions:
                self.object_positions.remove(objectPos)

    def update_object_positions(self, *object_positions: tuple[Vector2]) -> None:
        self.selected_index = None
        self.object_positions = object_positions

    def bind_event(self, event: str, func: Callable) -> None:
        """Associates a function with an event, ensuring that the function is called whenever the event becomes active. Events: Select, Drag, Release, Move"""

        match event:
            case "Select":
                self.select_event = func

            case "Drag":
                self.drag_event = func

            case "Release":
                self.release_event = func

            case "Move":
                self.move_event = func

            case other:
                raise NotEventError(
                    f"The provided value ({other}) is not recognized as an event."
                )

    def update_selected_object(self) -> None:
        mouse_pos = Vector2(pygame.mouse.get_pos())
        mouse_left = pygame.mouse.get_pressed()[0]

        if not mouse_left and self.selected_index != None:
            # if the mouse x is closer to the right cell then the left one it will round it to the highest intger
            if (mouse_pos.x % self.cell_size) >= (self.cell_size / 2):
                newX = ceil(mouse_pos.x / self.cell_size) * self.cell_size
            # if the mouse x is closer to the left cell then the right one it will round it to the lowest intger
            else:
                newX = floor(mouse_pos.x / self.cell_size) * self.cell_size

            # if the mouse y is closer to the top cell then the bottom one it will round it to the highest intger
            if (mouse_pos.y % self.cell_size) >= (self.cell_size / 2):
                newY = ceil(mouse_pos.y / self.cell_size) * self.cell_size
            # if the mouse y is closer to the bottom cell then the top one it will round it to the lowest intger
            else:
                newY = floor(mouse_pos.y / self.cell_size) * self.cell_size

            self.object_positions[self.selected_index] = Vector2(newX, newY)

            if hasattr(self, "release_event"):
                self.release_event(EventInfo(newX, newY, self.selected_index))

            if hasattr(self, "move_event"):
                self.move_event(EventInfo(newX, newY, self.selected_index))

            self.selected_index = None
            return

        if self.selected_index == None:
            for index, objectPos in enumerate(self.object_positions):
                if objectPos.distance_to(mouse_pos) <= self.select_dist and mouse_left:
                    if hasattr(self, "select_event"):
                        self.select_event(EventInfo(mouse_pos.x, mouse_pos.y, index))

                    self.selected_index = index
        else:
            self.object_positions[self.selected_index] = mouse_pos

            if hasattr(self, "drag_event"):
                self.drag_event(
                    EventInfo(mouse_pos.x, mouse_pos.y, self.selected_index)
                )

            if hasattr(self, "move_event"):
                self.move_event(
                    EventInfo(mouse_pos.x, mouse_pos.y, self.selected_index)
                )

    def update_cell_size(self, amount: int) -> None:
        self.cell_size = min(max(self.cell_size + amount, 1), WINDOW_SIZE[0])

    def draw_grid(self, screen: pygame.Surface) -> None:
        if self.cell_size == 1:
            return

        for j in range(int(WINDOW_SIZE[0] / self.cell_size)):
            pygame.draw.line(
                screen,
                GRID_COLOR,
                (0, j * self.cell_size),
                (WINDOW_SIZE[0], j * self.cell_size),
            )

        for i in range(int(WINDOW_SIZE[1] / self.cell_size)):
            pygame.draw.line(
                screen,
                GRID_COLOR,
                (i * self.cell_size, 0),
                (i * self.cell_size, WINDOW_SIZE[1]),
            )
