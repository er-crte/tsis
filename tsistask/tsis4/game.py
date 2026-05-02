import pygame
import random
import os
from config import *

class SnakeGameLogic:
    def __init__(self, settings, personal_best):
        self.settings = settings
        self.personal_best = personal_best
        
        try:
            img_path = os.path.join("assets", "food.jpg")
            self.food_image = pygame.image.load(img_path).convert_alpha()
            self.food_image = pygame.transform.scale(self.food_image, (BLOCK_SIZE, BLOCK_SIZE))
        except:
            self.food_image = pygame.Surface((BLOCK_SIZE, BLOCK_SIZE))
            self.food_image.fill(RED)

        self.reset()

    def reset(self):
        self.snake = [(WIDTH//2, HEIGHT//2)]
        self.dx, self.dy = BLOCK_SIZE, 0
        self.score = 0
        self.level = 1
        self.food_eaten = 0
        self.base_speed = 5
        self.speed = self.base_speed
        
        self.foods = []
        self.obstacles = []
        self.powerup = None
        self.powerup_spawn_time = 0
        
        self.active_effect = None
        self.effect_end_time = 0
        self.shield_active = False
        
        self.game_over = False
        self.generate_obstacles()
        self.spawn_food()

    def generate_obstacles(self):
        self.obstacles = []
        if self.level >= 3:
            num_blocks = self.level * 2
            for _ in range(num_blocks):
                while True:
                    ox = random.randrange(0, WIDTH, BLOCK_SIZE)
                    oy = random.randrange(0, HEIGHT, BLOCK_SIZE)
                    if (ox, oy) not in self.snake and abs(ox - WIDTH//2) > 100:
                        self.obstacles.append((ox, oy))
                        break

    def spawn_food(self):
        self.foods = []
        self.foods.append({"pos": self.get_empty_pos(), "type": "normal", "color": RED})
        if random.random() < 0.3:
            self.foods.append({"pos": self.get_empty_pos(), "type": "poison", "color": DARK_RED})

    def spawn_powerup(self):
        if self.powerup is None and random.random() < 0.05:
            ptype = random.choice(["speed", "slow", "shield"])
            color = BLUE if ptype == "speed" else CYAN if ptype == "slow" else YELLOW
            self.powerup = {"pos": self.get_empty_pos(), "type": ptype, "color": color}
            self.powerup_spawn_time = pygame.time.get_ticks()

    def get_empty_pos(self):
        while True:
            x = random.randrange(0, WIDTH, BLOCK_SIZE)
            y = random.randrange(0, HEIGHT, BLOCK_SIZE)
            pos = (x, y)
            if pos not in self.snake and pos not in self.obstacles:
                return pos

    def change_dir(self, dx, dy):
        if (self.dx, self.dy) != (-dx, -dy):
            self.dx, self.dy = dx, dy

    def update(self):
        if self.game_over: return
        
        now = pygame.time.get_ticks()
        
        if self.active_effect and now > self.effect_end_time:
            self.speed = self.base_speed
            self.active_effect = None

        if self.powerup and now - self.powerup_spawn_time > 8000:
            self.powerup = None

        head_x, head_y = self.snake[0]
        new_head = (head_x + self.dx, head_y + self.dy)

        hit_wall = new_head[0] < 0 or new_head[0] >= WIDTH or new_head[1] < 0 or new_head[1] >= HEIGHT
        hit_self_or_obstacle = new_head in self.snake or new_head in self.obstacles

        if hit_wall or hit_self_or_obstacle:
            if self.shield_active:
                self.shield_active = False
                return 
            else:
                self.game_over = True
                return

        self.snake.insert(0, new_head)
        ate_food = False

        for food in self.foods[:]:
            if new_head == food["pos"]:
                ate_food = True
                self.foods.remove(food)
                if food["type"] == "normal":
                    self.score += 10
                    self.food_eaten += 1
                elif food["type"] == "poison":
                    self.snake = self.snake[:-2]
                    if len(self.snake) <= 1:
                        self.game_over = True
                        return

        if self.powerup and new_head == self.powerup["pos"]:
            ptype = self.powerup["type"]
            if ptype == "speed":
                self.speed = self.base_speed + 10
                self.active_effect = "speed"
                self.effect_end_time = now + 5000
            elif ptype == "slow":
                self.speed = max(5, self.base_speed - 5)
                self.active_effect = "slow"
                self.effect_end_time = now + 5000
            elif ptype == "shield":
                self.shield_active = True
            self.powerup = None

        if not ate_food and not self.game_over:
            self.snake.pop()
            
        if not any(f["type"] == "normal" for f in self.foods):
            self.spawn_food()
            
        self.spawn_powerup()

        if self.food_eaten >= 5:
            self.level += 1
            self.food_eaten = 0
            self.base_speed += 2
            if not self.active_effect: self.speed = self.base_speed
            self.generate_obstacles()

    def draw(self, surface):
        surface.fill(BLUE)
        if self.settings.get("grid_overlay"):
            for x in range(0, WIDTH, BLOCK_SIZE):
                pygame.draw.line(surface, (30, 30, 30), (x, 0), (x, HEIGHT))
            for y in range(0, HEIGHT, BLOCK_SIZE):
                pygame.draw.line(surface, (30, 30, 30), (0, y), (WIDTH, y))

        for obs in self.obstacles:
            pygame.draw.rect(surface, GRAY, (obs[0], obs[1], BLOCK_SIZE, BLOCK_SIZE))

        for food in self.foods:
            if food["type"] == "normal":
                surface.blit(self.food_image, (food["pos"][0], food["pos"][1]))
            else:
                pygame.draw.rect(surface, food["color"], (food["pos"][0], food["pos"][1], BLOCK_SIZE, BLOCK_SIZE))
                
        if self.powerup:
            pygame.draw.circle(surface, self.powerup["color"], 
                               (self.powerup["pos"][0] + BLOCK_SIZE//2, self.powerup["pos"][1] + BLOCK_SIZE//2), BLOCK_SIZE//2)

        color = tuple(self.settings.get("snake_color"))
        for segment in self.snake:
            pygame.draw.rect(surface, color, (segment[0], segment[1], BLOCK_SIZE, BLOCK_SIZE))
            if self.shield_active:
                pygame.draw.rect(surface, YELLOW, (segment[0], segment[1], BLOCK_SIZE, BLOCK_SIZE), 2)