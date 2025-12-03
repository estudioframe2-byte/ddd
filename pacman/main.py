import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions
TILE_SIZE = 40
MAZE_WIDTH = 20
MAZE_HEIGHT = 15
SCREEN_WIDTH = TILE_SIZE * MAZE_WIDTH
SCREEN_HEIGHT = TILE_SIZE * MAZE_HEIGHT

# Colors
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
OUP_BLUE = (0, 33, 71) # Oxford Blue approx
LIGHT_GREY = (245, 245, 245)

# Fonts
# We use SysFont to ensure it runs without external font files, but try to use Arial or sans-serif
FONT_TITLE = pygame.font.SysFont('arial', 40, bold=True)
FONT_SUBTITLE = pygame.font.SysFont('arial', 24)
FONT_BODY = pygame.font.SysFont('arial', 18)
GAME_FONT = pygame.font.Font(None, 36)
GAME_OVER_FONT = pygame.font.Font(None, 72)

# Initial Maze Layout
# 1 = wall, 0 = path, 2 = pellet
INITIAL_MAZE = [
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

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Oxford University Press")
        self.clock = pygame.time.Clock()
        self.state = "MENU" # MENU or GAME

        # Menu assets
        self.play_button_rect = pygame.Rect(50, 350, 270, 50)

        # Initialize game state variables
        self.init_game_state()

    def init_game_state(self):
        # Reset maze and entities
        self.maze = [row[:] for row in INITIAL_MAZE]
        self.player_x = TILE_SIZE * 1.5
        self.player_y = TILE_SIZE * 1.5
        self.player_speed = 3
        self.player_radius = 15
        self.score = 0
        self.game_over = False
        self.ghost = Ghost(TILE_SIZE * 18.5, TILE_SIZE * 13.5, RED, self.maze)
        self.pellets = []
        for row_idx, row in enumerate(self.maze):
            for col_idx, tile in enumerate(row):
                if tile == 2:
                    self.pellets.append(pygame.Rect(col_idx * TILE_SIZE + TILE_SIZE // 2 - 5, row_idx * TILE_SIZE + TILE_SIZE // 2 - 5, 10, 10))

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if self.state == "MENU":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = event.pos
                    if self.play_button_rect.collidepoint(mouse_pos):
                        self.state = "GAME"
                        self.init_game_state()

            elif self.state == "GAME":
                 if self.game_over:
                     if event.type == pygame.KEYDOWN:
                         if event.key == pygame.K_r:
                             self.init_game_state()
                         elif event.key == pygame.K_m:
                             self.state = "MENU"

        if self.state == "GAME" and not self.game_over:
            keys = pygame.key.get_pressed()
            self.update_player(keys)

        return True

    def update_player(self, keys):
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

    def draw(self):
        if self.state == "MENU":
            self.draw_menu()
        elif self.state == "GAME":
            self.draw_game()
        pygame.display.flip()

    def draw_menu(self):
        self.screen.fill(WHITE)

        # Header Background
        pygame.draw.rect(self.screen, OUP_BLUE, (0, 0, SCREEN_WIDTH, 80))

        # Logo Text
        logo_text = FONT_TITLE.render("Oxford University Press", True, WHITE)
        self.screen.blit(logo_text, (20, 20))

        # Navigation (Static simulated links)
        nav_items = ["Products & Services", "New Thinking", "About Us"]
        x_offset = 20
        y_nav = 100
        for item in nav_items:
            # Simulated hover effect or just blue text
            text = FONT_BODY.render(item, True, OUP_BLUE)
            self.screen.blit(text, (x_offset, y_nav))
            x_offset += 180

        # Hero Section
        hero_y_start = 160
        hero_bg_rect = pygame.Rect(0, hero_y_start, SCREEN_WIDTH, 300)
        # Maybe a light grey background for hero section
        pygame.draw.rect(self.screen, LIGHT_GREY, hero_bg_rect)

        # "Word of the Year" text
        woty_text = FONT_TITLE.render("The Oxford Word of the Year", True, BLACK)
        self.screen.blit(woty_text, (50, hero_y_start + 40))

        year_text = FONT_TITLE.render("2025 is...", True, BLACK)
        self.screen.blit(year_text, (50, hero_y_start + 90))

        rage_bait_text = FONT_TITLE.render("rage bait", True, RED)
        self.screen.blit(rage_bait_text, (200, hero_y_start + 90))

        desc_text = FONT_SUBTITLE.render("Our experts have analysed the data and decided on a winner.", True, BLACK)
        self.screen.blit(desc_text, (50, hero_y_start + 150))

        # Play Button (Reveal the winner)
        pygame.draw.rect(self.screen, OUP_BLUE, self.play_button_rect)
        btn_text = FONT_SUBTITLE.render("Reveal the winner ->", True, WHITE)
        # Center text in button
        text_rect = btn_text.get_rect(center=self.play_button_rect.center)
        self.screen.blit(btn_text, text_rect)

        # Footer
        footer_rect = pygame.Rect(0, SCREEN_HEIGHT - 60, SCREEN_WIDTH, 60)
        pygame.draw.rect(self.screen, OUP_BLUE, footer_rect)
        footer_text = FONT_BODY.render("© 2025 Oxford University Press", True, WHITE)
        self.screen.blit(footer_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 35))

    def draw_game(self):
        self.screen.fill(BLACK)
        for row_idx, row in enumerate(self.maze):
            for col_idx, tile in enumerate(row):
                if tile == 1:
                    pygame.draw.rect(self.screen, BLUE, (col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE))
                elif tile == 2:
                    pygame.draw.circle(self.screen, WHITE, (col_idx * TILE_SIZE + TILE_SIZE // 2, row_idx * TILE_SIZE + TILE_SIZE // 2), 5)

        self.ghost.draw(self.screen)
        pygame.draw.circle(self.screen, YELLOW, (self.player_x, self.player_y), self.player_radius)

        score_text = GAME_FONT.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

        if self.game_over:
            game_over_text = GAME_OVER_FONT.render("Game Over", True, RED)
            self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 50))
            restart_text = GAME_FONT.render("Press R to Restart or M for Menu", True, WHITE)
            self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 + 20))

    def run(self):
        while True:
            if not self.handle_input():
                break
            self.draw()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
