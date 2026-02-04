import pygame
import random

# Initialize Pygame
pygame.init()

# Screen dimensions
CELL_SIZE = 40
GRID_WIDTH = 10
GRID_HEIGHT = 10
SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (192, 192, 192)
DARK_GRAY = (128, 128, 128)
RED = (255, 0, 0)

# Fonts
font = pygame.font.Font(None, 36)

# Create the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Minesweeper")

# Questions and Answers (in Spanish)
questions = [
    {
        "question": "¿En qué campo ganó Marie Curie su primer Premio Nobel?",
        "options": ["Física", "Química", "Medicina", "Literatura"],
        "answer": "Física"
    },
    {
        "question": "¿Qué elemento descubrió Marie Curie?",
        "options": ["Oxígeno", "Hidrógeno", "Polonio", "Carbono"],
        "answer": "Polonio"
    },
    {
        "question": "¿Junto a quién ganó Marie Curie su primer Premio Nobel?",
        "options": ["Albert Einstein", "Pierre Curie y Henri Becquerel", "Niels Bohr", "Max Planck"],
        "answer": "Pierre Curie y Henri Becquerel"
    },
    {
        "question": "¿Cuál es el segundo elemento que descubrió Marie Curie?",
        "options": ["Radio", "Uranio", "Torio", "Plutonio"],
        "answer": "Radio"
    },
    {
        "question": "¿En qué año ganó Marie Curie su segundo Premio Nobel?",
        "options": ["1903", "1911", "1921", "1934"],
        "answer": "1911"
    }
]

# Game variables
MINES = 5 # Reduced for more frequent questions
board = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
revealed = [[False for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
mines_answered = 0
game_over = False
game_over_message = ""

def place_mines():
    for r in range(GRID_HEIGHT):
        for c in range(GRID_WIDTH):
            board[r][c] = 0
    mine_positions = []
    while len(mine_positions) < MINES:
        pos = (random.randint(0, GRID_HEIGHT - 1), random.randint(0, GRID_WIDTH - 1))
        if pos not in mine_positions:
            mine_positions.append(pos)
            board[pos[0]][pos[1]] = -1

    for r in range(GRID_HEIGHT):
        for c in range(GRID_WIDTH):
            if board[r][c] == -1:
                continue
            count = 0
            for i in range(-1, 2):
                for j in range(-1, 2):
                    if 0 <= r + i < GRID_HEIGHT and 0 <= c + j < GRID_WIDTH and board[r + i][c + j] == -1:
                        count += 1
            board[r][c] = count

def reset_board():
    global revealed, mines_answered, game_over
    revealed = [[False for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    mines_answered = 0
    game_over = False
    place_mines()

flagged = [[False for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

def draw_board():
    for row in range(GRID_HEIGHT):
        for col in range(GRID_WIDTH):
            rect = pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if revealed[row][col]:
                pygame.draw.rect(screen, WHITE, rect)
                pygame.draw.rect(screen, DARK_GRAY, rect, 1)
                if board[row][col] == -1:
                    pygame.draw.circle(screen, BLACK, rect.center, CELL_SIZE // 4)
                elif board[row][col] > 0:
                    draw_text(str(board[row][col]), font, BLACK, screen, rect.x + 15, rect.y + 10)
            else:
                pygame.draw.rect(screen, GRAY, rect)
                pygame.draw.rect(screen, DARK_GRAY, rect, 1)
                if flagged[row][col]:
                    draw_text("F", font, RED, screen, rect.x + 15, rect.y + 10)

def draw_text(text, font, color, surface, x, y):
    textobj = font.render(text, 1, color)
    textrect = textobj.get_rect()
    textrect.topleft = (x, y)
    surface.blit(textobj, textrect)

def show_question(question_data, clock):
    question_screen = True
    selected_option = -1

    options_rects = []
    for i, option in enumerate(question_data["options"]):
        rect = pygame.Rect(20, 100 + i * 50, SCREEN_WIDTH - 40, 40)
        options_rects.append(rect)

    while question_screen:
        screen.fill(WHITE)
        draw_text(question_data["question"], font, BLACK, screen, 20, 30)

        for i, option in enumerate(question_data["options"]):
            pygame.draw.rect(screen, GRAY, options_rects[i])
            draw_text(option, font, BLACK, screen, options_rects[i].x + 10, options_rects[i].y + 10)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left click
                    for i, rect in enumerate(options_rects):
                        if rect.collidepoint(event.pos):
                            selected_option = i
                            question_screen = False
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]:
                    selected_option = event.key - pygame.K_1
                    question_screen = False

        pygame.display.flip()
        clock.tick(60)

    return selected_option

def show_main_menu():
    play_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 20, 200, 40)
    quit_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 40, 200, 40)

    menu_open = True
    while menu_open:
        screen.fill(BLACK)
        draw_text("Minesweeper Quiz", font, WHITE, screen, SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 100)

        pygame.draw.rect(screen, GRAY, play_button)
        pygame.draw.rect(screen, GRAY, quit_button)

        draw_text("Play", font, BLACK, screen, play_button.x + 70, play_button.y + 10)
        draw_text("Quit", font, BLACK, screen, quit_button.x + 70, quit_button.y + 10)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if play_button.collidepoint(event.pos):
                        menu_open = False
                    if quit_button.collidepoint(event.pos):
                        pygame.quit()
                        exit()

        pygame.display.flip()
        clock.tick(60)

def show_game_over_menu():
    play_again_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 20, 200, 40)
    quit_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 40, 200, 40)

    menu_open = True
    while menu_open:
        screen.fill(BLACK)
        draw_text(game_over_message, font, RED, screen, SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 100)

        pygame.draw.rect(screen, GRAY, play_again_button)
        pygame.draw.rect(screen, GRAY, quit_button)

        draw_text("Play Again", font, BLACK, screen, play_again_button.x + 40, play_again_button.y + 10)
        draw_text("Quit", font, BLACK, screen, quit_button.x + 70, quit_button.y + 10)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if play_again_button.collidepoint(event.pos):
                        reset_board()
                        menu_open = False
                    if quit_button.collidepoint(event.pos):
                        pygame.quit()
                        exit()

        pygame.display.flip()
        clock.tick(60)


# Game loop
running = True
clock = pygame.time.Clock()
show_main_menu()
place_mines()

while running:
    if game_over:
        show_game_over_menu()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            x, y = event.pos
            col = x // CELL_SIZE
            row = y // CELL_SIZE
            if event.button == 1: # Left click
                if not revealed[row][col] and not flagged[row][col]:
                    revealed[row][col] = True
                    if board[row][col] == -1:
                        question = random.choice(questions)
                        selected_option_index = show_question(question, clock)
                        if selected_option_index is not None:
                            selected_option = question["options"][selected_option_index]
                            if selected_option == question["answer"]:
                                mines_answered += 1
                                if mines_answered == MINES:
                                    game_over = True
                                    game_over_message = "¡Ganaste!"
                            else:
                                reset_board()
            elif event.button == 3: # Right click
                if not revealed[row][col]:
                    flagged[row][col] = not flagged[row][col]

    if not game_over:
        for r in range(GRID_HEIGHT):
            for c in range(GRID_WIDTH):
                if revealed[r][c] and board[r][c] == 0:
                    for i in range(-1, 2):
                        for j in range(-1, 2):
                            if 0 <= r + i < GRID_HEIGHT and 0 <= c + j < GRID_WIDTH:
                                revealed[r + i][c + j] = True


    # Drawing code here
    if not game_over:
        screen.fill(BLACK)
        draw_board()

    # Update the display
    pygame.display.flip()

    # Cap the frame rate
    clock.tick(60)

# Quit Pygame
pygame.quit()
