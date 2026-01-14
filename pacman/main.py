import pygame
import random
import os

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

# Stripe Colors
STRIPE_BG_START = (60, 60, 80) # Dark greyish
STRIPE_BG_END = (100, 100, 140) # Lighter
STRIPE_ACCENT = (99, 91, 255) # Blurple
STRIPE_TEXT_MAIN = (255, 255, 255)
STRIPE_TEXT_SEC = (200, 200, 200)

# Game States
MENU = 0
GAME = 1

# Maze layout (1 = wall, 0 = path, 2 = pellet)
maze_template = [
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
    def __init__(self, x, y, color, maze_ref):
        self.x = x
        self.y = y
        self.color = color
        self.radius = 15
        self.speed = 2
        self.direction = random.choice(['up', 'down', 'left', 'right'])
        self.maze_ref = maze_ref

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
        for row_idx, row in enumerate(self.maze_ref):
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
        pygame.display.set_caption("Stripe Pac-Man")
        self.clock = pygame.time.Clock()
        self.state = MENU

        # Fonts
        self.font_h1 = pygame.font.SysFont("Arial", 48, bold=True)
        self.font_h2 = pygame.font.SysFont("Arial", 28)
        self.font_p = pygame.font.SysFont("Arial", 18)
        self.font_nav = pygame.font.SysFont("Arial", 16, bold=True)

        # Load assets
        self.logo = None
        logo_path = os.path.join("pacman", "assets", "stripe_logo.png")
        if os.path.exists(logo_path):
            try:
                self.logo = pygame.image.load(logo_path)
                # Aspect ratio is roughly 2.5:1. Width 100 -> Height 40
                self.logo = pygame.transform.smoothscale(self.logo, (100, 40))
            except Exception as e:
                print(f"Could not load logo: {e}")

        self.init_game()

        # Menu Scroll
        self.scroll_y = 0
        self.max_scroll = 1000 # Allow scrolling down

        # Initialize button rect to avoid AttributeError on first frame
        self.btn_start_rect = pygame.Rect(0, 0, 0, 0)

    def init_game(self):
        self.player_x = TILE_SIZE * 1.5
        self.player_y = TILE_SIZE * 1.5
        self.player_speed = 3
        self.player_radius = 15
        self.score = 0
        self.game_over = False
        self.maze_layout = [row[:] for row in maze_template]
        self.ghost = Ghost(TILE_SIZE * 18.5, TILE_SIZE * 13.5, RED, self.maze_layout)
        self.pellets = []
        for row_idx, row in enumerate(self.maze_layout):
            for col_idx, tile in enumerate(row):
                if tile == 2:
                    self.pellets.append(pygame.Rect(col_idx * TILE_SIZE + TILE_SIZE // 2 - 5, row_idx * TILE_SIZE + TILE_SIZE // 2 - 5, 10, 10))

    def handle_input(self, event):
        if self.state == MENU:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left click
                    mouse_pos = event.pos
                    # Check button clicks (accounting for scroll)
                    if self.btn_start_rect.collidepoint(mouse_pos):
                        self.state = GAME
                        self.init_game()
            elif event.type == pygame.MOUSEWHEEL:
                self.scroll_y -= event.y * 20
                self.scroll_y = max(0, min(self.scroll_y, self.max_scroll))

        elif self.state == GAME:
            if self.game_over:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.state = MENU

    def update_game(self):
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
            for row_idx, row in enumerate(self.maze_layout):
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
            for row_idx, row in enumerate(self.maze_layout):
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
                    self.maze_layout[pellet.y // TILE_SIZE][pellet.x // TILE_SIZE] = 0
                    self.score += 10

            self.ghost.move()

            ghost_rect = pygame.Rect(self.ghost.x - self.ghost.radius, self.ghost.y - self.ghost.radius, self.ghost.radius * 2, self.ghost.radius * 2)
            if player_rect.colliderect(ghost_rect):
                self.game_over = True

    def draw_menu(self):
        # Draw Mesh Gradient Background (Simplified)
        self.screen.fill(STRIPE_BG_START)

        # Helper to apply scroll
        def y_pos(y):
            return y - self.scroll_y

        # Navbar
        nav_height = 80
        # Draw background for navbar (fixed position usually, but let's scroll content under it or have it fixed?
        # Real website has it fixed on top. Let's make it fixed.)

        # Draw content first (behind navbar)

        # Hero Section
        hero_y = 120
        headline = "Infraestructura financiera\npara aumentar tus ingresos"
        subhead = "Únete a los millones de empresas que usan Stripe para\naceptar pagos, integrar servicios financieros y\ncrear un negocio más rentable."

        # Draw Headline
        lines = headline.split('\n')
        curr_y = y_pos(hero_y)
        for line in lines:
            text_surf = self.font_h1.render(line, True, STRIPE_TEXT_MAIN)
            self.screen.blit(text_surf, (50, curr_y))
            curr_y += 60

        # Draw Subhead
        curr_y += 20
        lines = subhead.split('\n')
        for line in lines:
            text_surf = self.font_p.render(line, True, STRIPE_TEXT_SEC)
            self.screen.blit(text_surf, (50, curr_y))
            curr_y += 25

        # Buttons
        curr_y += 40
        btn_w, btn_h = 160, 45
        self.btn_start_rect = pygame.Rect(50, curr_y, btn_w, btn_h) # Store for click detection, but need to adjust for scroll in event loop?
        # Actually in event loop we use raw mouse pos, so we need to reverse transform.
        # Or better: Store rect as absolute coord and adjust mouse pos or draw pos.
        # Let's keep rect absolute (in scrolled world) for logic, but draw it relative.

        # Wait, if rect is absolute, event loop needs to add scroll_y to mouse_y to collide.
        # But `collidepoint` takes screen coords. So rect should be screen coords.
        # If scrolling moves buttons, rect needs to be updated every frame.
        self.btn_start_rect = pygame.Rect(50, y_pos(hero_y + 200), btn_w, btn_h)

        pygame.draw.rect(self.screen, STRIPE_ACCENT, self.btn_start_rect, border_radius=20)
        btn_text = self.font_nav.render("Empieza ahora", True, WHITE)
        text_rect = btn_text.get_rect(center=self.btn_start_rect.center)
        self.screen.blit(btn_text, text_rect)

        # Secondary Button
        btn_sec_rect = pygame.Rect(230, y_pos(hero_y + 200), btn_w, btn_h)
        pygame.draw.rect(self.screen, STRIPE_TEXT_MAIN, btn_sec_rect, border_radius=20, width=0) # Filled white? No, usually outline or dark.
        # Stripe secondary is usually just text or light bg.
        # Let's make it white text with arrow.
        btn_sec_text = self.font_nav.render("Contacta con ventas >", True, STRIPE_TEXT_MAIN)
        text_rect_sec = btn_sec_text.get_rect(center=btn_sec_rect.center)
        self.screen.blit(btn_sec_text, text_rect_sec)

        # Visuals (Right side)
        # Draw a "Phone" and "Card" abstractly
        visual_x = 450
        visual_y = y_pos(hero_y)

        # Phone body
        pygame.draw.rect(self.screen, BLACK, (visual_x, visual_y, 200, 400), border_radius=30)
        pygame.draw.rect(self.screen, WHITE, (visual_x + 10, visual_y + 10, 180, 380), border_radius=20)

        # Fake UI inside phone
        pygame.draw.rect(self.screen, (240, 240, 240), (visual_x + 20, visual_y + 50, 160, 100)) # Chart area
        # Chart line
        points = [(visual_x + 20, visual_y + 130), (visual_x + 60, visual_y + 100), (visual_x + 100, visual_y + 120), (visual_x + 140, visual_y + 70), (visual_x + 180, visual_y + 90)]
        pygame.draw.lines(self.screen, STRIPE_ACCENT, False, points, 3)

        # Pay button inside phone
        pygame.draw.rect(self.screen, STRIPE_ACCENT, (visual_x + 30, visual_y + 300, 140, 40), border_radius=10)

        # Floating Credit Card
        card_rect = pygame.Rect(visual_x - 50, visual_y + 250, 180, 110)
        pygame.draw.rect(self.screen, (50, 50, 60), card_rect, border_radius=10)
        pygame.draw.rect(self.screen, (200, 200, 200), (card_rect.x + 20, card_rect.y + 70, 80, 10)) # Numbers
        pygame.draw.circle(self.screen, (255, 0, 0), (card_rect.right - 30, card_rect.bottom - 20), 10) # Logo circles
        pygame.draw.circle(self.screen, (255, 255, 0), (card_rect.right - 15, card_rect.bottom - 20), 10)

        # New Section: Soluciones Modulares
        section_y = y_pos(hero_y + 450)

        # Section Headline
        sec_head = "Soluciones modulares"
        sec_head_surf = self.font_nav.render(sec_head.upper(), True, STRIPE_ACCENT)
        self.screen.blit(sec_head_surf, (50, section_y))

        # Section Title
        sec_title = "Un paquete completamente integrado"
        sec_title_surf = self.font_h2.render(sec_title, True, WHITE)
        self.screen.blit(sec_title_surf, (50, section_y + 30))

        # Grid of boxes
        grid_y = section_y + 80
        grid_items = ["Payments", "Billing", "Connect", "Payouts"]
        for i, item in enumerate(grid_items):
            bx = 50 + (i % 2) * 160
            by = grid_y + (i // 2) * 100

            pygame.draw.rect(self.screen, (80, 80, 100), (bx, by, 150, 90), border_radius=10)
            item_text = self.font_nav.render(item, True, WHITE)
            self.screen.blit(item_text, (bx + 10, by + 10))

        # Draw Navbar (Fixed on top)
        pygame.draw.rect(self.screen, STRIPE_BG_START, (0, 0, SCREEN_WIDTH, nav_height))
        if self.logo:
            self.screen.blit(self.logo, (50, 20))
        else:
            logo_text = self.font_h1.render("stripe", True, WHITE)
            self.screen.blit(logo_text, (50, 10))

        # Nav Links
        links = ["Productos", "Soluciones", "Desarrolladores", "Recursos", "Tarifas"]
        nav_x = 200
        for link in links:
            text = self.font_nav.render(link, True, WHITE)
            self.screen.blit(text, (nav_x, 30))
            nav_x += text.get_width() + 30

        # Sign in / Menu
        signin = self.font_nav.render("Iniciar sesión >", True, WHITE)
        self.screen.blit(signin, (SCREEN_WIDTH - 150, 30))

    def draw_game(self):
        self.screen.fill(BLACK)
        for row_idx, row in enumerate(self.maze_layout):
            for col_idx, tile in enumerate(row):
                if tile == 1:
                    pygame.draw.rect(self.screen, BLUE, (col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE))
                elif tile == 2: # Should check logic, pellets are removed from list but maze layout updated?
                     # My update logic updates maze_layout. So drawing from maze_layout is correct if 2 remains there?
                     # Wait, `maze[pellet.y // TILE_SIZE][pellet.x // TILE_SIZE] = 0` updates layout.
                     # So drawing pellets from maze_layout loop is insufficient if I want to draw them.
                     # Actually, original code drew from `maze` check.
                     # But pellets are also in `pellets` list.
                     pass

        # Draw pellets from list
        for pellet in self.pellets:
            pygame.draw.circle(self.screen, WHITE, pellet.center, 5)

        self.ghost.draw(self.screen)

        # Draw Pac-Man
        pygame.draw.circle(self.screen, YELLOW, (int(self.player_x), int(self.player_y)), self.player_radius)

        # Draw the score
        score_text = pygame.font.Font(None, 36).render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

        if self.game_over:
            game_over_text = pygame.font.Font(None, 72).render("Game Over", True, RED)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(game_over_text, text_rect)

            restart_text = pygame.font.Font(None, 36).render("Press Space to Menu", True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(restart_text, restart_rect)

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self.handle_input(event)

            if self.state == MENU:
                self.draw_menu()
            elif self.state == GAME:
                self.update_game()
                self.draw_game()

            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
