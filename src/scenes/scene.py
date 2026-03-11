import pygame

from ..objects.fairy import Fairy
from ..objects.unicorn import Unicorn

class Scene:
    """Base class for all game states."""
    def __init__(self, game):
        self.game = game

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game.pop_scene()

    def update(self, delta_time: float = 0): pass
    def draw(self, screen): pass
