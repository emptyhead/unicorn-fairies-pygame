import pygame
from .scene import Scene
from ..objects.fairy import Fairy
from ..objects.unicorn import Unicorn

class Playing(Scene):
    def __init__(self, game):
        super().__init__(game)
        # Create unicorn once, not every frame
        self.unicorn = Unicorn("Sparkle", "A magical pink unicorn", 50, x=200, y=200)

    def handle_events(self, events):
        # All events should call parent event just in case
        super().handle_events(events)  # Handle ESC key to pop scene

    def update(self, delta_time: float = 0):
        # Update unicorn needs
        self.unicorn.update(delta_time)

    def draw(self, screen):
        screen.fill("green") # Placeholder for Level 1
        # create a fairy and draw on screen
        fairy = Fairy("Fairy", "Description", 10, x=100, y=100)
        fairy.draw(screen)
        # draw the unicorn (created once in __init__)
        self.unicorn.draw(screen)