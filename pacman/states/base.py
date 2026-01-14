import pygame

class BaseState:
    def __init__(self, game):
        self.game = game

    def handle_input(self, event):
        pass

    def update(self):
        pass

    def draw(self, screen):
        pass

    def enter_state(self):
        pass

    def exit_state(self):
        pass
