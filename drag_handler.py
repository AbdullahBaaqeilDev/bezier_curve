import pygame
from pygame.math import Vector2
from math import floor, ceil
from typing import Callable
from settings import *


class NotEventError(Exception):

    def __init__(self, message: str = "Not an event") -> None:
        super().__init__(message)

class EventInfo:

    def __init__(self, x: float|int, y: float|int, index: int) -> None:
        
        self.x = x
        self.y = y
        self.index = index
    
    def __rper__(self) -> str:

        return f"<EventInfo x={self.x}, y={self.y}, index={self.index}>"

class DragHandler:

    def __init__(self, objectPositions: tuple[Vector2], selectDist: float|int = 5, cellSize: int = 1) -> None:

        self.objectPositions = objectPositions
        self.selectDist = selectDist
        self.cell_size = cellSize

        self.selectedIndex: int = None
    
    def addObjectPositions(self, *objectPositions: tuple[Vector2]) -> None:
        
        for objectPos in objectPositions:
            self.objectPositions.append(objectPos)
    
    def removeObjectPositions(self, *objectPositions: tuple[Vector2]) -> None:
        
        for objectPos in objectPositions:

            if objectPos in self.objectPositions:
                self.objectPositions.remove(objectPos)
    
    def updateObjectPositions(self, *objectPositions: tuple[Vector2]) -> None:
        
        self.selectedIndex = None
        self.objectPositions = objectPositions

    def bind_event(self, event: str, func: Callable) -> None:
        """ Associates a function with an event, ensuring that the function is called whenever the event becomes active. Events: Select, Drag, Release, Move """

        match event:

            case "Select":
                self.selectEvent = func

            case "Drag":
                self.dragEvent = func

            case "Release":
                self.releaseEvent = func

            case "Move":
                self.moveEvent = func

            case other:
                raise NotEventError(f"The provided value ({other}) is not recognized as an event.")

    def update_selected_object(self) -> None:
        
        mousePos = Vector2(pygame.mouse.get_pos())
        mouseLeft = pygame.mouse.get_pressed()[0]

        if not mouseLeft and self.selectedIndex != None:
            
            # if the mouse x is closer to the right cell then the left one it will round it to the highest intger
            if (mousePos.x % self.cell_size) >= (self.cell_size / 2):
                newX = ceil(mousePos.x / self.cell_size) * self.cell_size
            # if the mouse x is closer to the left cell then the right one it will round it to the lowest intger
            else:
                newX = floor(mousePos.x / self.cell_size) * self.cell_size
            
            # if the mouse y is closer to the top cell then the bottom one it will round it to the highest intger
            if (mousePos.y % self.cell_size) >= (self.cell_size / 2):
                newY = ceil(mousePos.y / self.cell_size) * self.cell_size
            # if the mouse y is closer to the bottom cell then the top one it will round it to the lowest intger
            else:
                newY = floor(mousePos.y / self.cell_size) * self.cell_size

            self.objectPositions[self.selectedIndex] = Vector2(newX, newY)

            if hasattr(self, "releaseEvent"):
                self.releaseEvent(EventInfo(newX, newY, self.selectedIndex))

            if hasattr(self, "moveEvent"):
                self.moveEvent(EventInfo(newX, newY, self.selectedIndex))

            self.selectedIndex = None
            return

        if self.selectedIndex == None:

            for index, objectPos in enumerate(self.objectPositions):
                
                if objectPos.distance_to(mousePos) <= self.selectDist and mouseLeft:

                    if hasattr(self, "selectEvent"):
                        self.selectEvent(EventInfo(mousePos.x, mousePos.y, index))

                    self.selectedIndex = index
        else:

            self.objectPositions[self.selectedIndex] = mousePos

            if hasattr(self, "dragEvent"):
                self.dragEvent(EventInfo(mousePos.x, mousePos.y, self.selectedIndex))

            if hasattr(self, "moveEvent"):
                self.moveEvent(EventInfo(mousePos.x, mousePos.y, self.selectedIndex))

    def updateCellSize(self, amount: int) -> None:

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
    