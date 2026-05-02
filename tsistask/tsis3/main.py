import pygame
import sys
from persistence import load_json, save_json, update_leaderboard
from ui import Button, TextInput
from racer import run_game

pygame.init()
WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 3: Racer Game")

settings_file = 'settings.json'
default_settings = {"sound": True, "car_color": "Red", "difficulty": "Medium"}
settings = load_json(settings_file, default_settings)

def draw_text(surface, text, x, y, size=36, color=(255, 255, 255)):
    font = pygame.font.Font(None, size)
    text_surf = font.render(text, True, color)
    surface.blit(text_surf, text_surf.get_rect(center=(x, y)))

def main():
    state = "MENU"
    username = "Player"
    last_score, last_dist = 0, 0
    
    btn_play = Button(100, 200, 200, 50, "Play")
    btn_lb = Button(100, 270, 200, 50, "Leaderboard")
    btn_set = Button(100, 340, 200, 50, "Settings")
    btn_quit = Button(100, 410, 200, 50, "Quit")
    btn_back = Button(100, 500, 200, 50, "Back")
    
    name_input = TextInput(100, 150, 200, 40)

    while True:
        screen.fill((30, 30, 50))
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if state == "MENU":
                name_input.handle_event(event)
                if btn_play.is_clicked(event):
                    username = name_input.text.strip() if name_input.text.strip() else "Player"
                    res_state, last_score, last_dist = run_game(screen, settings, username)
                    if res_state == "quit": 
                        pygame.quit()
                        sys.exit()
                    update_leaderboard(username, last_score, last_dist)
                    state = "GAME_OVER"
                if btn_lb.is_clicked(event): state = "LEADERBOARD"
                if btn_set.is_clicked(event): state = "SETTINGS"
                if btn_quit.is_clicked(event): 
                    pygame.quit()
                    sys.exit()
            
            elif state in ["LEADERBOARD", "SETTINGS", "GAME_OVER"]:
                if btn_back.is_clicked(event): 
                    state = "MENU"
                
                if state == "SETTINGS" and event.type == pygame.MOUSEBUTTONDOWN:
                    if 130 < event.pos[1] < 170:
                        diffs = ["Easy", "Medium", "Hard"]
                        settings["difficulty"] = diffs[(diffs.index(settings["difficulty"]) + 1) % 3]
                    elif 230 < event.pos[1] < 270:
                        colors = ["Red", "Blue", "Green"]
                        settings["car_color"] = colors[(colors.index(settings["car_color"]) + 1) % 3]
                    save_json(settings_file, settings)

        if state == "MENU":
            draw_text(screen, "RACER GAME", WIDTH//2, 80, 50)
            draw_text(screen, "Enter Name:", WIDTH//2, 130, 24)
            name_input.draw(screen)
            btn_play.draw(screen)
            btn_lb.draw(screen)
            btn_set.draw(screen)
            btn_quit.draw(screen)

        elif state == "LEADERBOARD":
            draw_text(screen, "TOP 10 SCORES", WIDTH//2, 50, 40)
            lb_data = load_json('leaderboard.json', [])
            for i, entry in enumerate(lb_data):
                txt = f"{i+1}. {entry['name']} - {entry['score']} pts"
                draw_text(screen, txt, WIDTH//2, 120 + i*30, 28)
            btn_back.draw(screen)

        elif state == "SETTINGS":
            draw_text(screen, "SETTINGS", WIDTH//2, 50, 40)
            draw_text(screen, f"Difficulty: {settings['difficulty']}", WIDTH//2, 150, 36)
            draw_text(screen, f"Car Color: {settings['car_color']}", WIDTH//2, 250, 36)
            draw_text(screen, "(Click text to change)", WIDTH//2, 320, 24, (150, 150, 150))
            btn_back.draw(screen)

        elif state == "GAME_OVER":
            draw_text(screen, "GAME OVER", WIDTH//2, 150, 50, (255, 50, 50))
            draw_text(screen, f"Score: {last_score}", WIDTH//2, 250, 36)
            draw_text(screen, f"Distance: {int(last_dist)}m", WIDTH//2, 300, 36)
            btn_back.text = "Main Menu"
            btn_back.draw(screen)

        pygame.display.flip()

if __name__ == "__main__":
    main()