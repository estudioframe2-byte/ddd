import pygame
import random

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

# Maze layout (1 = wall, 0 = path, 2 = pellet)
maze = [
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

# Create the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pac-Man")

# Player position
player_x = TILE_SIZE * 1.5
player_y = TILE_SIZE * 1.5
player_speed = 3
player_radius = 15
score = 0
font = pygame.font.Font(None, 36)
game_over_font = pygame.font.Font(None, 72)
game_over = False

# Ghost class
class Ghost:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.radius = 15
        self.speed = 2
        self.direction = random.choice(['up', 'down', 'left', 'right'])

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
        for row_idx, row in enumerate(maze):
            for col_idx, tile in enumerate(row):
                if tile == 1:
                    wall_rect = pygame.Rect(col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if ghost_rect.colliderect(wall_rect):
                        return True
        return False

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)

ghost = Ghost(TILE_SIZE * 18.5, TILE_SIZE * 13.5, RED)

pellets = []
for row_idx, row in enumerate(maze):
    for col_idx, tile in enumerate(row):
        if tile == 2:
            pellets.append(pygame.Rect(col_idx * TILE_SIZE + TILE_SIZE // 2 - 5, row_idx * TILE_SIZE + TILE_SIZE // 2 - 5, 10, 10))

def draw_maze():
    for row_idx, row in enumerate(maze):
        for col_idx, tile in enumerate(row):
            if tile == 1:
                pygame.draw.rect(screen, BLUE, (col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE))
            elif tile == 2:
                pygame.draw.circle(screen, WHITE, (col_idx * TILE_SIZE + TILE_SIZE // 2, row_idx * TILE_SIZE + TILE_SIZE // 2), 5)

# Game loop
running = True
clock = pygame.time.Clock()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if not game_over:
        keys = pygame.key.get_pressed()
        new_player_x = player_x
        new_player_y = player_y

        if keys[pygame.K_LEFT]:
            new_player_x -= player_speed
        if keys[pygame.K_RIGHT]:
            new_player_x += player_speed

        player_rect_x = pygame.Rect(new_player_x - player_radius, player_y - player_radius, player_radius * 2, player_radius * 2)
        collision_x = False
        for row_idx, row in enumerate(maze):
            for col_idx, tile in enumerate(row):
                if tile == 1:
                    wall_rect = pygame.Rect(col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if player_rect_x.colliderect(wall_rect):
                        collision_x = True
                        break
            if collision_x:
                break
        if not collision_x:
            player_x = new_player_x

        if keys[pygame.K_UP]:
            new_player_y -= player_speed
        if keys[pygame.K_DOWN]:
            new_player_y += player_speed

        player_rect_y = pygame.Rect(player_x - player_radius, new_player_y - player_radius, player_radius * 2, player_radius * 2)
        collision_y = False
        for row_idx, row in enumerate(maze):
            for col_idx, tile in enumerate(row):
                if tile == 1:
                    wall_rect = pygame.Rect(col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if player_rect_y.colliderect(wall_rect):
                        collision_y = True
                        break
            if collision_y:
                break
        if not collision_y:
            player_y = new_player_y

        player_rect = pygame.Rect(player_x - player_radius, player_y - player_radius, player_radius * 2, player_radius * 2)
        for pellet in pellets[:]:
            if player_rect.colliderect(pellet):
                pellets.remove(pellet)
                maze[pellet.y // TILE_SIZE][pellet.x // TILE_SIZE] = 0
                score += 10

        ghost.move()

        ghost_rect = pygame.Rect(ghost.x - ghost.radius, ghost.y - ghost.radius, ghost.radius * 2, ghost.radius * 2)
        if player_rect.colliderect(ghost_rect):
            game_over = True

    # Drawing code here
    screen.fill(BLACK)
    draw_maze()
    ghost.draw()

    # Draw Pac-Man
    pygame.draw.circle(screen, YELLOW, (player_x, player_y), player_radius)

    # Draw the score
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))

    if game_over:
        game_over_text = game_over_font.render("Game Over", True, RED)
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 50))

    # Update the display
    pygame.display.flip()

    # Cap the frame rate
    clock.tick(60)

# Quit Pygame
pygame.quit()
