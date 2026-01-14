import pygame
import random
from pacman.states.base import BaseState
from pacman.constants import *

class Ghost:
    def __init__(self, x, y, color, maze):
        self.x = x
        self.y = y
        self.color = color
        self.radius = 15
        self.speed = 2
        self.direction = random.choice(['up', 'down', 'left', 'right'])
        self.maze = maze

    def move(self):
        potential_x, potential_y = self.x, self.y
        if self.direction == 'up':
            potential_y -= self.speed
        elif self.direction == 'down':
            potential_y += self.speed
        elif self.direction == 'left':
            potential_x -= self.speed
        elif self.direction == 'right':
            potential_x += self.speed

        # Check for wall collisions and change direction if necessary
        if self.is_wall_collision(potential_x, potential_y):
            self.direction = random.choice(['up', 'down', 'left', 'right'])
        else:
            self.x, self.y = potential_x, potential_y

    def is_wall_collision(self, x, y):
        # Check collision with maze walls
        ghost_rect = pygame.Rect(x - self.radius, y - self.radius, self.radius * 2, self.radius * 2)
        for row_idx, row in enumerate(self.maze):
            for col_idx, tile in enumerate(row):
                if tile == 1:
                    wall_rect = pygame.Rect(col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if ghost_rect.colliderect(wall_rect):
                        return True
        return False

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)

class PacmanState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.reset_game()
        self.font = pygame.font.Font(None, 36)
        self.game_over_font = pygame.font.Font(None, 72)

    def reset_game(self):
        # Maze layout (1 = wall, 0 = path, 2 = pellet)
        self.maze = [
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1],
            [1, 2, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 2, 2, 1],
            [1, 2, 1, 2, 2, 2, 1, 2, 2, 2, 2, 2, 1, 2, 1, 2, 2, 2, 2, 1],
            [1, 2, 1, 2, 1, 1, 1, 2, 1, 1, 1, 2, 1, 2, 1, 2, 1, 1, 2, 1],
            [1, 2, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1],
            [1, 2, 1, 1, 1, 2, 1, 2, 1, 1, 1, 2, 1, 2, 1, 1, 1, 1, 2, 1],
            [1, 2, 2, 2, 1, 2, 1, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 1, 2, 1],
            [1, 1, 1, 2, 1, 2, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 2, 1, 2, 1],
            [1, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 1],
            [1, 2, 1, 1, 1, 1, 1, 1, 2, 1, 1, 2, 1, 1, 1, 2, 1, 1, 1, 1],
            [1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1],
            [1, 2, 1, 1, 1, 2, 2, 1, 1, 1, 1, 2, 1, 2, 1, 1, 1, 1, 2, 1],
            [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1],
            [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        ]
        self.player_x = TILE_SIZE * 1.5
        self.player_y = TILE_SIZE * 1.5
        self.player_speed = 3
        self.player_radius = 15
        self.score = 0
        self.game_over = False

        self.pellets = []
        for row_idx, row in enumerate(self.maze):
            for col_idx, tile in enumerate(row):
                if tile == 2:
                    self.pellets.append(pygame.Rect(col_idx * TILE_SIZE + TILE_SIZE // 2 - 5, row_idx * TILE_SIZE + TILE_SIZE // 2 - 5, 10, 10))

        self.ghost = Ghost(TILE_SIZE * 18.5, TILE_SIZE * 13.5, RED, self.maze)

    def enter_state(self):
        self.reset_game()

    def handle_input(self, event):
        # We handle input in update via key get_pressed, but could check for other things here
        pass

    def update(self):
        if not self.game_over:
            keys = pygame.key.get_pressed()
            new_player_x = self.player_x
            new_player_y = self.player_y

            if keys[pygame.K_LEFT]:
                new_player_x -= self.player_speed
            if keys[pygame.K_RIGHT]:
                new_player_x += self.player_speed

            player_rect_x = pygame.Rect(new_player_x - self.player_radius, self.player_y - self.player_radius, self.player_radius * 2, self.player_radius * 2)
            collision_x = False
            for row_idx, row in enumerate(self.maze):
                for col_idx, tile in enumerate(row):
                    if tile == 1:
                        wall_rect = pygame.Rect(col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                        if player_rect_x.colliderect(wall_rect):
                            collision_x = True
                            break
                if collision_x:
                    break
            if not collision_x:
                self.player_x = new_player_x

            if keys[pygame.K_UP]:
                new_player_y -= self.player_speed
            if keys[pygame.K_DOWN]:
                new_player_y += self.player_speed

            player_rect_y = pygame.Rect(self.player_x - self.player_radius, new_player_y - self.player_radius, self.player_radius * 2, self.player_radius * 2)
            collision_y = False
            for row_idx, row in enumerate(self.maze):
                for col_idx, tile in enumerate(row):
                    if tile == 1:
                        wall_rect = pygame.Rect(col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                        if player_rect_y.colliderect(wall_rect):
                            collision_y = True
                            break
                if collision_y:
                    break
            if not collision_y:
                self.player_y = new_player_y

            player_rect = pygame.Rect(self.player_x - self.player_radius, self.player_y - self.player_radius, self.player_radius * 2, self.player_radius * 2)
            for pellet in self.pellets[:]:
                if player_rect.colliderect(pellet):
                    self.pellets.remove(pellet)
                    self.maze[pellet.y // TILE_SIZE][pellet.x // TILE_SIZE] = 0
                    self.score += 10

            self.ghost.move()

            ghost_rect = pygame.Rect(self.ghost.x - self.ghost.radius, self.ghost.y - self.ghost.radius, self.ghost.radius * 2, self.ghost.radius * 2)
            if player_rect.colliderect(ghost_rect):
                self.game_over = True

    def draw(self, screen):
        screen.fill(BLACK)
        self.draw_maze(screen)
        self.ghost.draw(screen)

        # Draw Pac-Man
        pygame.draw.circle(screen, YELLOW, (self.player_x, self.player_y), self.player_radius)

        # Draw the score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        if self.game_over:
            game_over_text = self.game_over_font.render("Game Over", True, RED)
            screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 50))

    def draw_maze(self, screen):
        for row_idx, row in enumerate(self.maze):
            for col_idx, tile in enumerate(row):
                if tile == 1:
                    pygame.draw.rect(screen, BLUE, (col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE))
                elif tile == 2:
                    pygame.draw.circle(screen, WHITE, (col_idx * TILE_SIZE + TILE_SIZE // 2, row_idx * TILE_SIZE + TILE_SIZE // 2), 5)
