import json
import os

def load_json(filepath, default_data):
    if os.path.exists(filepath):
        with open(filepath, 'r') as file:
            try:
                return json.load(file)
            except json.JSONDecodeError:
                return default_data
    return default_data

def save_json(filepath, data):
    with open(filepath, 'w') as file:
        json.dump(data, file, indent=4)

def update_leaderboard(username, score, distance):
    filename = 'leaderboard.json'
    leaderboard = load_json(filename, [])
    leaderboard.append({"name": username, "score": score, "distance": int(distance)})
    leaderboard = sorted(leaderboard, key=lambda x: x['score'], reverse=True)[:10]
    save_json(filename, leaderboard)