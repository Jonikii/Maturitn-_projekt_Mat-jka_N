import pygame
import sys
from settings import *
from menu import Menu
from game import Game
from login import LoginScreen  # 1. import prihlasovaci obrazovky

# zapnuti pygame a nastaveni okna
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("OUT OF RAM")
clock = pygame.time.Clock()

# inicializace obrazovek a pisma
menu = Menu(screen)
game = Game(screen)
login_screen = LoginScreen(screen)  # 2. vytvoreni instance login obrazovky
font_placeholder = pygame.font.SysFont("Arial", 24, bold=True)

# rizeni stavu - menu, login, hra, nastaveni
game_state = "MENU"

# smycka
running = True
while running:
    events = pygame.event.get()

    # zpracovani jednotlivych udalosti
    for event in events:
        if event.type == pygame.QUIT:  # kdyz uzivatel zavre okno
            running = False

        # udalosti dostavaji tlacitka a zjisteni stavu
        if game_state == "MENU":
            new_state = menu.handle_event(event)
            if new_state == "EXIT":
                running = False
            elif new_state == "GAME":
                game_state = "LOGIN"  # 3. po kliknuti na Start jde hrac nejdriv na login
            elif new_state == "SETTINGS":
                game_state = "SETTINGS"

        # esc - zpatky z nastaveni (hra i login si ESC resi samy)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if game_state == "SETTINGS":
                    game_state = "MENU"

    # vykresleni oken podle udalosti
    # menu
    if game_state == "MENU":
        menu.draw()

    # 4. prihlaseni pred spustenim hry
    elif game_state == "LOGIN":
        new_state, logged_user = login_screen.handle_events(events)
        if new_state == "MENU":
            game_state = "MENU"
        elif new_state == "GAME" and logged_user:
            game.current_player = logged_user
            game.reset_game()
            game_state = "GAME"
        login_screen.draw()

    # hra
    elif game_state == "GAME":
        new_state = game.handle_events(events)
        if new_state == "MENU":
            game_state = "MENU"
        game.update()
        game.draw()

    # nastaveni
    elif game_state == "SETTINGS":
        screen.fill((26, 26, 26))
        txt = font_placeholder.render("TBD", True, COLOR_TEXT)
        screen.blit(txt, txt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))

    # obnovovani aby to fungovalo
    pygame.display.flip()
    clock.tick(60)

# konec smycky
pygame.quit()
sys.exit()