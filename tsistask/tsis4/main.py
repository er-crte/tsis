import pygame
import sys
from config import *
from db import Database
from game import SnakeGameLogic

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 4: Advanced Snake")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)
title_font = pygame.font.SysFont("Arial", 48, bold=True)

db = Database()
settings = load_settings()

def draw_text(text, font, color, surface, x, y, center=False):
    textobj = font.render(text, True, color)
    textrect = textobj.get_rect()
    if center: textrect.center = (x, y)
    else: textrect.topleft = (x, y)
    surface.blit(textobj, textrect)
    return textrect

def main():
    state = "INPUT_NAME"
    username = ""
    game = None
    personal_best = 0

    while True:
        screen.fill(BLACK)
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if state == "INPUT_NAME":
            draw_text("Enter Username:", title_font, WHITE, screen, WIDTH//2, HEIGHT//2 - 50, center=True)
            draw_text(username + "_", font, GREEN, screen, WIDTH//2, HEIGHT//2 + 10, center=True)
            draw_text("Press ENTER to continue", font, GRAY, screen, WIDTH//2, HEIGHT//2 + 60, center=True)
            
            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN and username.strip():
                        personal_best = db.get_personal_best(username)
                        state = "MENU"
                    elif event.key == pygame.K_BACKSPACE:
                        username = username[:-1]
                    else:
                        if len(username) < 15 and event.unicode.isprintable():
                            username += event.unicode

        elif state == "MENU":
            draw_text("SNAKE GAME", title_font, GREEN, screen, WIDTH//2, 100, center=True)
            draw_text("1. Play", font, WHITE, screen, WIDTH//2, 250, center=True)
            draw_text("2. Leaderboard", font, WHITE, screen, WIDTH//2, 300, center=True)
            draw_text("3. Settings", font, WHITE, screen, WIDTH//2, 350, center=True)
            draw_text("4. Quit", font, WHITE, screen, WIDTH//2, 400, center=True)

            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        game = SnakeGameLogic(settings, personal_best)
                        state = "PLAYING"
                    elif event.key == pygame.K_2: state = "LEADERBOARD"
                    elif event.key == pygame.K_3: state = "SETTINGS"
                    elif event.key == pygame.K_4:
                        pygame.quit(); sys.exit()

        elif state == "PLAYING":
            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP: game.change_dir(0, -BLOCK_SIZE)
                    elif event.key == pygame.K_DOWN: game.change_dir(0, BLOCK_SIZE)
                    elif event.key == pygame.K_LEFT: game.change_dir(-BLOCK_SIZE, 0)
                    elif event.key == pygame.K_RIGHT: game.change_dir(BLOCK_SIZE, 0)

            game.update()
            game.draw(screen)
            
            draw_text(f"Score: {game.score} | Level: {game.level}", font, WHITE, screen, 10, 10)
            draw_text(f"Best: {personal_best}", font, YELLOW, screen, WIDTH - 120, 10)

            if game.game_over:
                db.save_score(username, game.score, game.level)
                personal_best = db.get_personal_best(username)
                state = "GAME_OVER"

            pygame.display.update()
            clock.tick(game.speed)
            continue 

        elif state == "GAME_OVER":
            draw_text("GAME OVER", title_font, RED, screen, WIDTH//2, 200, center=True)
            draw_text(f"Final Score: {game.score}", font, WHITE, screen, WIDTH//2, 280, center=True)
            draw_text(f"Level Reached: {game.level}", font, WHITE, screen, WIDTH//2, 320, center=True)
            draw_text("Press 'R' to Retry or 'M' for Menu", font, GRAY, screen, WIDTH//2, 400, center=True)

            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        game.reset()
                        state = "PLAYING"
                    elif event.key == pygame.K_m:
                        state = "MENU"

        elif state == "LEADERBOARD":
            draw_text("TOP 10 LEADERBOARD", title_font, YELLOW, screen, WIDTH//2, 50, center=True)
            top_scores = db.get_top_10()
            y_offset = 120
            draw_text("Rank | User | Score | Level | Date", font, WHITE, screen, 100, y_offset)
            pygame.draw.line(screen, WHITE, (100, y_offset+30), (700, y_offset+30))
            for i, row in enumerate(top_scores):
                y = y_offset + 40 + i * 30
                draw_text(f"{i+1}. {row[0]} - Score: {row[1]} (Lvl {row[2]}) on {row[3]}", font, WHITE, screen, 100, y)
            
            draw_text("Press 'B' to Go Back", font, GRAY, screen, WIDTH//2, 550, center=True)
            for event in events:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_b:
                    state = "MENU"

        elif state == "SETTINGS":
            draw_text("SETTINGS", title_font, GREEN, screen, WIDTH//2, 50, center=True)
            draw_text(f"1. Grid Overlay: {'ON' if settings['grid_overlay'] else 'OFF'}", font, WHITE, screen, 100, 150)
            draw_text(f"2. Color: {'GREEN' if settings['snake_color']==GREEN else 'RED' if settings['snake_color']==RED else 'BLUE'}", font, WHITE, screen, 100, 200)
            draw_text("Press 'B' to Save & Back", font, GRAY, screen, WIDTH//2, 550, center=True)

            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        settings['grid_overlay'] = not settings['grid_overlay']
                    elif event.key == pygame.K_2:
                        if settings['snake_color'] == GREEN: settings['snake_color'] = RED
                        elif settings['snake_color'] == RED: settings['snake_color'] = BLUE
                        else: settings['snake_color'] = GREEN
                    elif event.key == pygame.K_b:
                        save_settings(settings)
                        state = "MENU"

        pygame.display.update()
        clock.tick(30)

if __name__ == "__main__":
    main()