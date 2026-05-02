import json

WIDTH, HEIGHT = 800, 600
BLOCK_SIZE = 20

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
DARK_RED = (139, 0, 0)
GREEN = (0, 255, 0)
GRAY = (100, 100, 100)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)

DB_CONFIG = {
    "dbname": "snake_db",
    "user": "postgres",
    "password": "your_password",
    "host": "localhost",
    "port": "5432"
}

def load_settings():
    try:
        with open("settings.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"snake_color": GREEN, "grid_overlay": False, "sound": True}

def save_settings(settings):
    with open("settings.json", "w") as f:
        json.dump(settings, f, indent=4)