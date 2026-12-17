from pathlib import Path
import pygame
from database import over_prihlaseni

# najde cestu k adresari pres parent - gamefiles -> assets
ASSETS_DIR = Path(__file__).parent / "assets"


class LoginScreen:
    """Prihlasovaci obrazovka pred spustenim samotne hry, sladěna s menu."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.width, self.height = self.screen.get_size()

        # 1. Nacteni stejneho pozadi jako v menu + jemne ztmaveni pro citelnost
        raw_bg = pygame.image.load(ASSETS_DIR / "menubg.png").convert()
        self.bg = pygame.transform.scale(raw_bg, (self.width, self.height))
        self.overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 140))

        # Barvy
        self.white = (255, 255, 255)
        self.gray = (170, 170, 170)
        self.dark = (20, 20, 20)
        self.error_color = (255, 80, 80)

        # Fonty (stejne jako ve hre - Arial)
        self.font_title = pygame.font.SysFont("Arial", 64, bold=True)
        self.font = pygame.font.SysFont("Arial", 36, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 28)

        # 2. Rozmisteni poli a tlacitka na stred obrazovky
        box_w, box_h = 600, 70
        center_x = (self.width - box_w) // 2
        start_y = 360
        mezera = 60

        self.rect_user = pygame.Rect(center_x, start_y, box_w, box_h)
        self.rect_pass = pygame.Rect(center_x, self.rect_user.bottom + mezera + 30, box_w, box_h)
        self.rect_submit = pygame.Rect(center_x, self.rect_pass.bottom + mezera, box_w, box_h + 10)

        self.username = ""
        self.password = ""
        self.active_field = "user"  # "user" nebo "pass"
        self.error_msg = ""

    def reset(self) -> None:
        """Vycisti pole hesla a chybovou hlasku."""
        self.password = ""
        self.error_msg = ""
        self.active_field = "user"

    def _try_login(self) -> tuple[str | None, str | None]:
        """Overi udaje v databazi."""
        if over_prihlaseni(self.username, self.password):
            logged_user = self.username.strip()
            self.reset()
            return "GAME", logged_user
        self.error_msg = "Spatne jmeno nebo heslo!"
        return None, None

    def handle_events(self, events: list[pygame.event.Event]) -> tuple[str | None, str | None]:
        """Vraci dvojici (novy_stav, uzivatelske_jmeno)."""
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.rect_user.collidepoint(event.pos):
                    self.active_field = "user"
                elif self.rect_pass.collidepoint(event.pos):
                    self.active_field = "pass"
                elif self.rect_submit.collidepoint(event.pos):
                    return self._try_login()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.reset()
                    return "MENU", None

                # Mazani znaku
                elif event.key == pygame.K_BACKSPACE:
                    if self.active_field == "user":
                        self.username = self.username[:-1]
                    else:
                        self.password = self.password[:-1]

                # Odeslani Enterem
                elif event.key == pygame.K_RETURN:
                    return self._try_login()

                # Psani textu
                else:
                    if event.unicode and event.unicode.isprintable():
                        if self.active_field == "user" and len(self.username) < 30:
                            self.username += event.unicode
                        elif self.active_field == "pass" and len(self.password) < 40:
                            self.password += event.unicode

        return None, None

    def draw(self) -> None:
        """Vykresli prihlasovaci obrazovku ve stylu menu."""
        # Stejne pozadi jako v menu + ztmaveni
        self.screen.blit(self.bg, (0, 0))
        self.screen.blit(self.overlay, (0, 0))

        cx = self.width // 2

        # Nadpis
        title = self.font_title.render("LOG IN", True, self.white)
        self.screen.blit(title, title.get_rect(center=(cx, 250)))

        # Pole uzivatelskeho jmena
        lbl_user = self.font_small.render("Uživatelské jméno:", True, self.white)
        self.screen.blit(lbl_user, (self.rect_user.x, self.rect_user.y - 38))
        pygame.draw.rect(self.screen, (0, 0, 0, 180), self.rect_user)
        color_u = self.white if self.active_field == "user" else self.gray
        pygame.draw.rect(self.screen, color_u, self.rect_user, 3)
        txt_user = self.font.render(self.username, True, self.white)
        self.screen.blit(txt_user, (self.rect_user.x + 18, self.rect_user.y + 14))

        # Pole hesla (skryte hvezdickami)
        lbl_pass = self.font_small.render("Heslo:", True, self.white)
        self.screen.blit(lbl_pass, (self.rect_pass.x, self.rect_pass.y - 38))
        pygame.draw.rect(self.screen, (0, 0, 0, 180), self.rect_pass)
        color_p = self.white if self.active_field == "pass" else self.gray
        pygame.draw.rect(self.screen, color_p, self.rect_pass, 3)
        txt_pass = self.font.render("*" * len(self.password), True, self.white)
        self.screen.blit(txt_pass, (self.rect_pass.x + 18, self.rect_pass.y + 14))

        # Klikaci tlacitko LOG IN
        pygame.draw.rect(self.screen, self.white, self.rect_submit)
        btn_txt = self.font.render("LOG IN", True, self.dark)
        self.screen.blit(btn_txt, btn_txt.get_rect(center=self.rect_submit.center))

        # Chybova hlaska
        if self.error_msg:
            err = self.font.render(self.error_msg, True, self.error_color)
            self.screen.blit(err, err.get_rect(center=(cx, self.rect_submit.bottom + 50)))