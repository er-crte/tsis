import psycopg2
from config import DB_CONFIG

class Database:
    def __init__(self):
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()
            self.init_db()
        except Exception as e:
            print(e)
            self.conn = None

    def init_db(self):
        if not self.conn: return
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS players (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL
            );
            CREATE TABLE IF NOT EXISTS game_sessions (
                id SERIAL PRIMARY KEY,
                player_id INTEGER REFERENCES players(id),
                score INTEGER NOT NULL,
                level_reached INTEGER NOT NULL,
                played_at TIMESTAMP DEFAULT NOW()
            );
        ''')
        self.conn.commit()

    def save_score(self, username, score, level):
        if not self.conn: return
        self.cursor.execute(
            "INSERT INTO players (username) VALUES (%s) ON CONFLICT (username) DO NOTHING RETURNING id;",
            (username,)
        )
        self.cursor.execute("SELECT id FROM players WHERE username = %s;", (username,))
        player_id = self.cursor.fetchone()[0]
        
        self.cursor.execute(
            "INSERT INTO game_sessions (player_id, score, level_reached) VALUES (%s, %s, %s);",
            (player_id, score, level)
        )
        self.conn.commit()

    def get_top_10(self):
        if not self.conn: return []
        self.cursor.execute('''
            SELECT p.username, g.score, g.level_reached, g.played_at::date 
            FROM game_sessions g
            JOIN players p ON g.player_id = p.id
            ORDER BY g.score DESC LIMIT 10;
        ''')
        return self.cursor.fetchall()

    def get_personal_best(self, username):
        if not self.conn: return 0
        self.cursor.execute('''
            SELECT MAX(g.score) FROM game_sessions g
            JOIN players p ON g.player_id = p.id
            WHERE p.username = %s;
        ''', (username,))
        res = self.cursor.fetchone()
        return res[0] if res and res[0] else 0