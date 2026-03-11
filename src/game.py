import pygame
from .settings import *
from .scenes.mainMenu import MainMenu

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.delta_time = 0  # Time since last frame in seconds

        # Pass self(game) to scene so it can access game without importing it
        # Importing game into scene could cause circular imports
        self.scene_stack = [MainMenu(self)]

    def push_scene(self, new_scene):
        self.scene_stack.append(new_scene)

    def pop_scene(self):
        if self.scene_stack:
            self.scene_stack.pop()

    def run(self):
        while self.running:
            # 1 get events
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False

            # If there's 
            if not self.scene_stack:
                self.running = False
                continue

            scene = self.scene_stack[-1]

            # 2 delegate to current scene
            scene.handle_events(events)

            # events could potentially pop a scene, so check if there's no scene or if the scene has changed. If so skip the rest of this loop.
            if not self.scene_stack or self.scene_stack[-1] != scene:
                continue

            # Calculate delta time before update
            self.delta_time = self.clock.tick(FPS) / 1000.0  # Convert ms to seconds

            scene.update(self.delta_time)

            # 3 draw the current scene
            self.screen.fill("black") # Clear screen before drawing
            scene.draw(self.screen)
            pygame.display.flip()
        pygame.quit()