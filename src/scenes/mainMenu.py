import pygame
from .scene import Scene
from .playing import Playing

class MainMenu(Scene):
    def handle_events(self, events):
        # All events should call parent event just in case
        super().handle_events(events)  # Handle ESC key to pop scene
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.game.push_scene(Playing(self.game))

    def draw(self, screen):
        screen.fill("blue") # Placeholder for Menu
