import sqlite3
import json


DATABASE_NAME = "save_data.db"


def create_database():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS save_data (
            id INTEGER PRIMARY KEY,
            health INTEGER,
            energy INTEGER,
            hunger INTEGER,
            morale INTEGER,
            current_event_index INTEGER,
            investigated_signal INTEGER,
            game_over INTEGER,
            ending_type TEXT,
            result_message TEXT,
            inventory TEXT,
            day INTEGER
        )
    """)

    try:
        cursor.execute("ALTER TABLE save_data ADD COLUMN day INTEGER DEFAULT 1")
    except:
        pass

    connection.commit()
    connection.close()


def save_game(player, current_event_index, investigated_signal, game_over, ending_type, result_message, day):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("DELETE FROM save_data")

    cursor.execute("""
        INSERT INTO save_data (
            id,
            health,
            energy,
            hunger,
            morale,
            current_event_index,
            investigated_signal,
            game_over,
            ending_type,
            result_message,
            inventory,
            day
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        1,
        player.health,
        player.energy,
        player.hunger,
        player.morale,
        current_event_index,
        int(investigated_signal),
        int(game_over),
        ending_type,
        result_message,
        json.dumps(player.inventory),
        day
    ))

    connection.commit()
    connection.close()


def load_game():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM save_data WHERE id = 1")
    row = cursor.fetchone()

    connection.close()

    if row is None:
        return None

    return {
        "health": row[1],
        "energy": row[2],
        "hunger": row[3],
        "morale": row[4],
        "current_event_index": row[5],
        "investigated_signal": bool(row[6]),
        "game_over": bool(row[7]),
        "ending_type": row[8],
        "result_message": row[9],
        "inventory": json.loads(row[10]),
        "day": row[11] if row[11] is not None else 1
    }


def delete_save():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("DELETE FROM save_data")

    connection.commit()
    connection.close()