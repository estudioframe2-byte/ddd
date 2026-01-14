import pygame
from pacman.states.base import BaseState
from pacman.constants import *

class UIElement:
    def __init__(self, x, y, width, height, color=None, text=None, font=None, text_color=BLACK, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.text = text
        self.font = font
        self.text_color = text_color
        self.action = action

    def draw(self, screen, scroll_y):
        draw_y = self.rect.y - scroll_y
        if draw_y + self.rect.height < 0 or draw_y > SCREEN_HEIGHT:
            return

        if self.color:
            pygame.draw.rect(screen, self.color, (self.rect.x, draw_y, self.rect.width, self.rect.height))

        if self.text and self.font:
            text_surf = self.font.render(self.text, True, self.text_color)
            text_rect = text_surf.get_rect(center=(self.rect.x + self.rect.width // 2, draw_y + self.rect.height // 2))
            screen.blit(text_surf, text_rect)

    def handle_click(self, pos, scroll_y):
        adjusted_rect = pygame.Rect(self.rect.x, self.rect.y - scroll_y, self.rect.width, self.rect.height)
        if adjusted_rect.collidepoint(pos):
            if self.action:
                self.action()
            return True
        return False

class TextBlock:
    def __init__(self, x, y, text, font, color=BLACK, width=None):
        self.x = x
        self.y = y
        self.text = text
        self.font = font
        self.color = color
        self.width = width
        self.rendered_lines = []
        if width:
            self.wrap_text()
        else:
            self.rendered_lines.append(self.font.render(text, True, color))

    def wrap_text(self):
        words = self.text.split(' ')
        lines = []
        current_line = []

        for word in words:
            current_line.append(word)
            test_line = ' '.join(current_line)
            if self.font.size(test_line)[0] > self.width:
                current_line.pop()
                lines.append(' '.join(current_line))
                current_line = [word]
        lines.append(' '.join(current_line))

        for line in lines:
            self.rendered_lines.append(self.font.render(line, True, self.color))

    def draw(self, screen, scroll_y):
        draw_y = self.y - scroll_y
        for line_surf in self.rendered_lines:
            if 0 <= draw_y + line_surf.get_height() and draw_y < SCREEN_HEIGHT:
                screen.blit(line_surf, (self.x, draw_y))
            draw_y += line_surf.get_height() + 5

class MenuState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.scroll_y = 0
        self.elements = []
        self.text_blocks = []

        # Fonts
        self.font_title = pygame.font.SysFont("Arial", 40, bold=True)
        self.font_subtitle = pygame.font.SysFont("Arial", 20)
        self.font_body = pygame.font.SysFont("Arial", 16)
        self.font_button = pygame.font.SysFont("Arial", 16, bold=True)
        self.font_nav = pygame.font.SysFont("Arial", 14, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 14)

        self.create_layout()

    def start_game(self):
        self.game.change_state("GAME")

    def create_layout(self):
        y_offset = 0

        # Navigation Bar (Fixed roughly)
        nav_items = ["Productos", "Soluciones", "Desarrolladores", "Recursos", "Tarifas"]
        x_offset = 100
        for item in nav_items:
            self.elements.append(UIElement(x_offset, 20, 100, 30, text=item, font=self.font_nav, text_color=STRIPE_TEXT))
            x_offset += 110

        y_offset += 80

        # Hero Section
        hero_bg = UIElement(0, y_offset, SCREEN_WIDTH, 400, color=WHITE) # Simplified gradient
        self.elements.append(hero_bg)

        self.text_blocks.append(TextBlock(50, y_offset + 50, "Infraestructura financiera", self.font_title, STRIPE_TEXT, 400))
        self.text_blocks.append(TextBlock(50, y_offset + 100, "para aumentar tus ingresos", self.font_title, STRIPE_TEXT, 400))

        self.text_blocks.append(TextBlock(50, y_offset + 160,
            "Únete a los millones de empresas que usan Stripe para aceptar pagos por Internet y en persona, integrar servicios financieros, lanzar nuevos modelos de ingresos personalizados y crear un negocio más rentable.",
            self.font_body, STRIPE_TEXT_LIGHT, 400))

        # Start Button
        start_btn = UIElement(50, y_offset + 280, 150, 40, color=STRIPE_BUTTON_BG, text="Empieza ahora", font=self.font_button, text_color=STRIPE_BUTTON_TEXT, action=self.start_game)
        self.elements.append(start_btn)

        sales_btn = UIElement(220, y_offset + 280, 180, 40, color=STRIPE_BG, text="Contacta con ventas", font=self.font_button, text_color=STRIPE_TEXT)
        self.elements.append(sales_btn)

        y_offset += 450

        # Logos Section
        logos_bg = UIElement(0, y_offset, SCREEN_WIDTH, 100, color=STRIPE_SECTION_BG)
        self.elements.append(logos_bg)

        logos = ["Amazon", "Salesforce", "Google", "Shopify", "BMW", "Maersk", "Twilio"]
        x_logo = 50
        for logo in logos:
            self.text_blocks.append(TextBlock(x_logo, y_offset + 40, logo, self.font_nav, STRIPE_TEXT_LIGHT))
            x_logo += 100

        y_offset += 150

        # Feature Section: Modular Solutions
        self.text_blocks.append(TextBlock(50, y_offset, "Soluciones modulares", self.font_subtitle, STRIPE_BUTTON_BG))
        self.text_blocks.append(TextBlock(50, y_offset + 30, "Un paquete completamente integrado de productos financieros y de pagos", self.font_title, STRIPE_TEXT, 700))
        self.text_blocks.append(TextBlock(50, y_offset + 90, "Reduce costes, aumenta los ingresos y gestiona tu empresa de forma más eficiente con una plataforma totalmente integrada impulsada por IA.", self.font_body, STRIPE_TEXT_LIGHT, 700))

        y_offset += 150

        features = [
            ("Payments", "Acepta pagos desde cualquier rincón del mundo"),
            ("Checkout", "Formulario de pago prediseñado"),
            ("Elements", "Componentes flexibles de interfaz de usuario"),
            ("Radar", "Prevención de fraude con IA"),
            ("Connect", "Pagos para plataformas"),
            ("Billing", "Gestión de suscripciones"),
            ("Invoicing", "Una sola vez o recurrente"),
            ("Issuing", "Tarjetas físicas y virtuales"),
            ("Terminal", "Pagos en persona")
        ]

        row_x = 50
        row_y = y_offset
        for i, (title, desc) in enumerate(features):
            card = UIElement(row_x, row_y, 220, 120, color=WHITE)
            self.elements.append(card)
            self.text_blocks.append(TextBlock(row_x + 10, row_y + 10, title, self.font_button, STRIPE_TEXT))
            self.text_blocks.append(TextBlock(row_x + 10, row_y + 40, desc, self.font_small, STRIPE_TEXT_LIGHT, 200))

            row_x += 240
            if (i + 1) % 3 == 0:
                row_x = 50
                row_y += 140

        y_offset = row_y + 50

        # Global Scale
        bg_scale = UIElement(0, y_offset, SCREEN_WIDTH, 400, color=STRIPE_PURPLE)
        self.elements.append(bg_scale)

        self.text_blocks.append(TextBlock(50, y_offset + 50, "Escala global", self.font_subtitle, WHITE))
        self.text_blocks.append(TextBlock(50, y_offset + 80, "El pilar del comercio internacional", self.font_title, WHITE, 600))
        self.text_blocks.append(TextBlock(50, y_offset + 140, "Con Stripe, transferir dinero es tan sencillo y programable como transferir datos.", self.font_body, WHITE, 600))

        stats = [
            ("500M+", "de solicitudes de API por día"),
            ("99,999 %", "tiempo de actividad histórico"),
            ("47+", "países con adquisición local"),
            ("135+", "divisas y métodos de pago")
        ]

        stat_x = 50
        stat_y = y_offset + 250
        for val, label in stats:
            self.text_blocks.append(TextBlock(stat_x, stat_y, val, self.font_title, WHITE))
            self.text_blocks.append(TextBlock(stat_x, stat_y + 50, label, self.font_small, WHITE, 150))
            stat_x += 180

        y_offset += 450

        # Developers Section
        self.text_blocks.append(TextBlock(50, y_offset, "Diseñado para desarrolladores", self.font_subtitle, STRIPE_BUTTON_BG))
        self.text_blocks.append(TextBlock(50, y_offset + 30, "Despliegue más rápido con API potentes", self.font_title, STRIPE_TEXT, 700))

        code_bg = UIElement(50, y_offset + 100, 700, 200, color=BLACK)
        self.elements.append(code_bg)

        code_snippet = """
import stripe
stripe.api_key = "sk_test_..."

payment_intent = stripe.PaymentIntent.create(
  amount=2000,
  currency="eur",
  payment_method_types=["card"],
)
"""
        code_lines = code_snippet.strip().split('\n')
        code_y = y_offset + 120
        font_mono = pygame.font.SysFont("Courier New", 14)
        for line in code_lines:
            self.text_blocks.append(TextBlock(70, code_y, line, font_mono, WHITE))
            code_y += 20

        y_offset += 350

        # Footer
        footer_bg = UIElement(0, y_offset, SCREEN_WIDTH, 300, color=STRIPE_SECTION_BG)
        self.elements.append(footer_bg)

        footer_links = [
            "Productos", "Tarifas", "Atlas", "Billing", "Checkout", "Climate", "Connect",
            "Soluciones", "Empresas", "Startups", "E-commerce", "SaaS", "Marketplaces",
            "Recursos", "Guías", "Historias de clientes", "Blog", "Documentación",
            "Empresa", "Empleos", "Sala de prensa", "Contacta con ventas"
        ]

        fx = 50
        fy = y_offset + 50
        for i, link in enumerate(footer_links):
            self.text_blocks.append(TextBlock(fx, fy, link, self.font_small, STRIPE_TEXT_LIGHT))
            fy += 25
            if (i + 1) % 6 == 0:
                fx += 180
                fy = y_offset + 50

        y_offset += 300
        self.max_scroll = y_offset - SCREEN_HEIGHT + 50

    def handle_input(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: # Left click
                for element in self.elements:
                    if element.handle_click(event.pos, self.scroll_y):
                        break
            elif event.button == 4: # Scroll Up
                self.scroll_y = max(0, self.scroll_y - 20)
            elif event.button == 5: # Scroll Down
                self.scroll_y = min(self.max_scroll, self.scroll_y + 20)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.scroll_y = max(0, self.scroll_y - 20)
            elif event.key == pygame.K_DOWN:
                self.scroll_y = min(self.max_scroll, self.scroll_y + 20)

    def update(self):
        pass

    def draw(self, screen):
        screen.fill(WHITE)

        for element in self.elements:
            element.draw(screen, self.scroll_y)

        for block in self.text_blocks:
            block.draw(screen, self.scroll_y)

        # Draw header background on top if we want it sticky, but simple is fine for now
