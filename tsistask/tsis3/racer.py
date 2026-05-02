import pygame
import random
import os

WIDTH, HEIGHT = 400, 600

class Player(pygame.sprite.Sprite):
    def __init__(self, color_name):
        super().__init__()
        
        img_path = os.path.join("assets", "car.jpg")
        if os.path.exists(img_path):
            raw_image = pygame.image.load(img_path).convert_alpha()
            self.image = pygame.transform.scale(raw_image, (40, 70))
        else:
            self.image = pygame.Surface((40, 70))
            self.image.fill((255, 0, 0))
            
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 100))
        self.base_speed = 5
        self.speed = self.base_speed
        self.shield_active = False

    def move(self, dx):
        self.rect.x += dx
        if self.rect.left < 20: self.rect.left = 20
        if self.rect.right > WIDTH - 20: self.rect.right = WIDTH - 20

class Entity(pygame.sprite.Sprite):
    def __init__(self, e_type, speed_mult=1.0):
        super().__init__()
        self.type = e_type
        self.speed = random.randint(3, 6) * speed_mult
        
        if self.type == "traffic":
            img_path = os.path.join("assets", "npccar.jpg")
            if os.path.exists(img_path):
                self.image = pygame.transform.scale(pygame.image.load(img_path).convert_alpha(), (40, 70))
            else:
                self.image = pygame.Surface((40, 70))
                self.image.fill((50, 50, 50))
        elif self.type == "obstacle":
            self.image = pygame.Surface((40, 40))
            self.image.fill((139, 69, 19))
        elif self.type in ["nitro", "shield", "repair"]:
            img_path = os.path.join("assets", "ball.jpg")
            if os.path.exists(img_path):
                self.image = pygame.transform.scale(pygame.image.load(img_path).convert_alpha(), (30, 30))
            else:
                self.image = pygame.Surface((30, 30))
                color = (0, 255, 255) if self.type == "nitro" else (255, 255, 0) if self.type == "shield" else (0, 255, 0)
                self.image.fill(color)
            self.timeout = 300
            
        lane_centers = [80, 200, 320]
        lane_x = random.choice(lane_centers)
        self.rect = self.image.get_rect(center=(lane_x, -50))

    def update(self):
        self.rect.y += self.speed
        if hasattr(self, 'timeout'):
            self.timeout -= 1
            if self.timeout <= 0:
                self.kill()
        if self.rect.top > HEIGHT:
            self.kill()

def run_game(screen, settings, username):
    clock = pygame.time.Clock()
    player = Player(settings.get("car_color", "Red"))
    
    diff_mult = {"Easy": 0.8, "Medium": 1.0, "Hard": 1.5}[settings.get("difficulty", "Medium")]
    
    entities = pygame.sprite.Group()
    all_sprites = pygame.sprite.Group()
    all_sprites.add(player)
    
    score = 0
    distance = 0
    active_powerup = None
    powerup_timer = 0
    
    running = True
    spawn_timer = 0
    bg_y = 0

    font = pygame.font.Font(None, 24)

    while running:
        current_diff_mult = diff_mult + (distance / 1000)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit", score, distance
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: player.move(-player.speed)
        if keys[pygame.K_RIGHT]: player.move(player.speed)

        spawn_timer += 1
        if spawn_timer > max(20, 60 / current_diff_mult):
            spawn_timer = 0
            rand_val = random.random()
            if rand_val < 0.6:
                e = Entity("traffic", current_diff_mult)
            elif rand_val < 0.9:
                e = Entity("obstacle", current_diff_mult)
            else:
                p_type = random.choice(["nitro", "shield", "repair"])
                e = Entity(p_type, current_diff_mult)
            
            if not pygame.sprite.spritecollideany(e, entities):
                entities.add(e)
                all_sprites.add(e)

        all_sprites.update()
        
        distance += (player.speed / 10) * current_diff_mult
        score = int(distance) + (500 if active_powerup == "repair" else 0)
        
        if active_powerup:
            powerup_timer -= 1
            if powerup_timer <= 0:
                active_powerup = None
                player.speed = player.base_speed
                player.shield_active = False

        hit_list = pygame.sprite.spritecollide(player, entities, False)
        for hit in hit_list:
            if hit.type == "traffic":
                if player.shield_active:
                    hit.kill()
                    player.shield_active = False
                    active_powerup = None
                elif active_powerup == "repair":
                    hit.kill()
                    active_powerup = None
                else:
                    running = False
            elif hit.type == "obstacle":
                if not player.shield_active:
                    player.speed = max(2, player.speed - 3)
                hit.kill()
            elif hit.type in ["nitro", "shield", "repair"]:
                active_powerup = hit.type
                if hit.type == "nitro":
                    player.speed = player.base_speed * 1.5
                    powerup_timer = 180
                elif hit.type == "shield":
                    player.shield_active = True
                    powerup_timer = 600
                elif hit.type == "repair":
                    powerup_timer = 300
                hit.kill()

        screen.fill((60, 60, 60))
        pygame.draw.rect(screen, (34, 139, 34), (0, 0, 20, HEIGHT))
        pygame.draw.rect(screen, (34, 139, 34), (WIDTH - 20, 0, 20, HEIGHT))
        pygame.draw.rect(screen, (255, 255, 255), (20, 0, 5, HEIGHT))
        pygame.draw.rect(screen, (255, 255, 255), (WIDTH - 25, 0, 5, HEIGHT))

        bg_y = (bg_y + player.speed) % 80
        for y in range(-80, HEIGHT, 80):
            pygame.draw.rect(screen, (255, 255, 255), (138, y + bg_y, 4, 40))
            pygame.draw.rect(screen, (255, 255, 255), (258, y + bg_y, 4, 40))

        all_sprites.draw(screen)
        
        if player.shield_active:
            pygame.draw.circle(screen, (255, 255, 0), player.rect.center, 50, 2)

        ui_text = [
            f"Score: {score}",
            f"Dist: {int(distance)}m",
            f"Power: {active_powerup.upper() if active_powerup else 'NONE'}"
        ]
        for i, text in enumerate(ui_text):
            surf = font.render(text, True, (255, 255, 255))
            screen.blit(surf, (10, 10 + i * 25))

        pygame.display.flip()
        clock.tick(60)

    return "game_over", score, distance