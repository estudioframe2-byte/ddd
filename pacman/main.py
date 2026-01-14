import pygame
import sys
import os

# Add the parent directory to sys.path to allow imports from pacman package
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pacman.constants import *
from pacman.states.menu import MenuState
from pacman.states.game import PacmanState

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Stripe Clone / Pac-Man")
        self.clock = pygame.time.Clock()
        self.running = True

        self.states = {
            "MENU": MenuState(self),
            "GAME": PacmanState(self)
        }
        self.current_state = self.states["MENU"]
        self.current_state.enter_state()

    def change_state(self, state_name):
        if state_name in self.states:
            self.current_state.exit_state()
            self.current_state = self.states[state_name]
            self.current_state.enter_state()

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                # Pass events to current state
                self.current_state.handle_input(event)

            self.current_state.update()
            self.current_state.draw(self.screen)

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
