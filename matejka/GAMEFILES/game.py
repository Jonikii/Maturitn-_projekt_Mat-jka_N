import random
import pygame
from database import init_db, uloz_skore

class Game:
    """herni smycka a fyzika"""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.width, self.height = self.screen.get_size()

        # barvy - zmenise na graficke assety
        self.bg_color = (18, 18, 28)
        self.white = (255, 255, 255)
        self.ground_color = self.white
        self.player_color = self.white
        self.obstacle_color = self.white
        self.text_color = self.white

        # fonty
        self.font_score = pygame.font.SysFont("Arial", 42, bold=True)
        self.font_gameover = pygame.font.SysFont("Arial", 72, bold=True)
        self.font_info = pygame.font.SysFont("Arial", 34, bold=True)
        

        # uroven podlahy vuci y
        self.ground_y = 850

        # Hrac 
        self.player = pygame.Rect(250, self.ground_y - 80, 80, 80)

        # Fyzika pohybu a skoku
        self.velocity_y = 0.0
        self.gravity = 1.2
        self.jump_power = -24.0
        self.is_jumping = False

        # prekazky 
        self.obstacles: list[pygame.Rect] = []
        self.spawn_timer = 0
        self.next_spawn_delay = 90  # nastaveni casovace pro generovani prekazek - pozdeji se bude menit
        self.base_speed = 12.0
        self.game_speed = self.base_speed

        # Stav hry - skore a game over
        self.score = 0.0
        self.game_over = False

        # Propojeni s databazi a vychozi hrac
        init_db()
        self.current_player = "Host"

    def reset_game(self) -> None:
        """Restart a reset promennych pokud se hrac restartuje"""
        self.player.bottom = self.ground_y
        self.velocity_y = 0.0
        self.is_jumping = False
        self.obstacles.clear()
        self.spawn_timer = 0
        self.next_spawn_delay = 90
        self.game_speed = self.base_speed
        self.score = 0.0
        self.game_over = False

    def handle_events(self, events: list[pygame.event.Event]) -> str | None:
        """zpracovani  vstupu"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                # Návrat do hlavního menu
                if event.key == pygame.K_ESCAPE:
                    self.reset_game()
                    return "MENU"

                # Skok (Mezerník nebo Šipka nahoru)
                if event.key in (pygame.K_SPACE, pygame.K_UP):
                    if not self.is_jumping and not self.game_over:
                        self.velocity_y = self.jump_power
                        self.is_jumping = True

                # Restart hry po nárazu (klávesa R)
                if event.key == pygame.K_r and self.game_over:
                    self.reset_game()

        return None

    def update(self) -> None:
        """aktualizace stavu hry, fyzika a kolize"""
        if self.game_over:
            return

        # skakani
        self.velocity_y += self.gravity
        self.player.y += int(self.velocity_y)

        # dopad na podlahu
        if self.player.bottom >= self.ground_y:
            self.player.bottom = self.ground_y
            self.velocity_y = 0.0
            self.is_jumping = False

        # generace prekatek a casovani generace
        self.spawn_timer += 1
        if self.spawn_timer >= self.next_spawn_delay:
            obs_size = 80
            new_obstacle = pygame.Rect(
                self.width,
                self.ground_y - obs_size,
                obs_size,
                obs_size,
            )
            self.obstacles.append(new_obstacle)
            self.spawn_timer = 0
            self.next_spawn_delay = random.randint(60, 110)

        # posun a kontola klizi
        for obs in self.obstacles[:]:
            obs.x -= int(self.game_speed)

            # odstraneni prekazky mimo obraz
            if obs.right < 0:
                self.obstacles.remove(obs)

            # Detekce narazu hrace do prekazky
            if self.player.colliderect(obs):
                if not self.game_over:
                    self.game_over = True
                    uloz_skore(self.current_player, int(self.score))

        # pricitani skore a zrychlovani hry - nastavitelne
        self.score += 0.25
        self.game_speed = self.base_speed + (self.score // 200)

    def draw(self) -> None:
        """Vykresli celou herni obrazovku"""
        # bg
        self.screen.fill(self.bg_color)

        # floor
        pygame.draw.line(
            self.screen,
            self.ground_color,
            (0, self.ground_y),
            (self.width, self.ground_y),
            4,
        )

        # Hrac vykresleni
        pygame.draw.rect(self.screen, self.player_color, self.player)

        # vykresleni prekazek
        for obs in self.obstacles:
            pygame.draw.rect(self.screen, self.obstacle_color, obs)

        # Zobrazeni skore
        score_surface = self.font_score.render(f"Score: {int(self.score)}", True, self.text_color)
        score_rect = score_surface.get_rect(topright=(self.width - 50, 40))
        self.screen.blit(score_surface, score_rect)

        # Obrazovka Game Over pri narazu
        if self.game_over:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))

            go_text = self.font_gameover.render("OUT OF RAM", True, self.white)
            go_rect = go_text.get_rect(center=(self.width // 2, self.height // 2 - 60))
            self.screen.blit(go_text, go_rect)

            final_score = self.font_info.render(
                f"Score: {int(self.score)}", True, self.white
            )
            final_rect = final_score.get_rect(center=(self.width // 2, self.height // 2 + 20))
            self.screen.blit(final_score, final_rect)

            hint_text = self.font_info.render(
                "R - Restart, esc - exit", True, self.white
            )
            hint_rect = hint_text.get_rect(center=(self.width // 2, self.height // 2 + 90))
            self.screen.blit(hint_text, hint_rect)