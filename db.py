from sqlite3 import connect, Connection, Cursor


class DataBases:
    CONNECTION: Connection = connect("db.db", check_same_thread=False)
    CURSOR: Cursor = CONNECTION.cursor()

    def __init__(self):
        self.users = self.Users()
        self.sessions = self.Sessions()
        self.notebooks = self.NoteBooks()
        self.canvases = self.UserCanvases()
        self.notes = self.Notes()
        self.chatbot = self.ChatBot()

    class Users:
        def __init__(self) -> None:
            self.create_table()

        @staticmethod
        def create_table() -> None:
            DataBases.CURSOR.execute("""CREATE TABLE IF NOT EXISTS Users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT,
                password_hash TEXT
            )""")
            DataBases.CONNECTION.commit()

        @staticmethod
        def is_user_in_db(login: str) -> bool:
            DataBases.CURSOR.execute("""SELECT * FROM Users WHERE login = ?""",
                                     (login,))
            return bool(DataBases.CURSOR.fetchone())

        def add_user(self, login: str, password: str) -> str:
            if self.is_user_in_db(login):
                return "User is already in db"

            DataBases.CURSOR.execute("""INSERT INTO Users VALUES (null, ?, ?)""",
                                     (login, password))
            DataBases.CONNECTION.commit()

            return "OK"

        def is_password_matches_password_in_db(self, login: str, password: str) -> bool:
            if not self.is_user_in_db(login):
                return False

            DataBases.CURSOR.execute("""SELECT password_hash FROM Users WHERE login = ?""",
                                     (login,))

            return DataBases.CURSOR.fetchone()[0] == password

        @staticmethod
        def get_user_id_by_login(login: str) -> int | None:
            DataBases.CURSOR.execute("""SELECT id FROM Users WHERE login = ?""",
                                     (login,))

            user_id = DataBases.CURSOR.fetchone()
            return user_id[0] if user_id else None

        @staticmethod
        def get_login_by_user_id(user_id: int) -> str | None:
            DataBases.CURSOR.execute("""SELECT login FROM Users WHERE id = ?""",
                                     (user_id,))

            user_id = DataBases.CURSOR.fetchone()
            return user_id[0] if user_id else None

        @staticmethod
        def change_password(login: str, new_password: str) -> None:
            DataBases.CURSOR.execute("""UPDATE Users SET password_hash = ? WHERE login = ?""",
                                     (new_password, login))

            DataBases.CONNECTION.commit()

    class Sessions:
        def __init__(self) -> None:
            self.create_table()

        @staticmethod
        def create_table() -> None:
            DataBases.CURSOR.execute("""CREATE TABLE IF NOT EXISTS Sessions (
                user_id INTEGER,
                session_id TEXT
            )""")
            DataBases.CONNECTION.commit()

        @staticmethod
        def add_session(user_id: int, session_id: str) -> None:
            DataBases.CURSOR.execute("""INSERT INTO Sessions VALUES (?, ?)""",
                                     (user_id, session_id))
            DataBases.CONNECTION.commit()

        @staticmethod
        def get_session_by_user_id(user_id: int) -> str | None:
            DataBases.CURSOR.execute("""SELECT session_id FROM Sessions WHERE user_id = ?""",
                                     (user_id,))

            session_id = DataBases.CURSOR.fetchone()
            return session_id[0] if session_id else None

        def user_has_sessions(self, user_id: int) -> bool:
            return self.get_session_by_user_id(user_id) is not None

        def set_session(self, user_id: int, session_id: str) -> None:
            if self.user_has_sessions(user_id):
                DataBases.CURSOR.execute("""UPDATE Sessions SET user_id = ?, session_id = ? WHERE user_id = ?""",
                                         (user_id, session_id, user_id))
            else:
                self.add_session(user_id, session_id)

            DataBases.CONNECTION.commit()

        def user_session_matches_session_in_db(self, user_id: int, session_id: int) -> bool:
            db_session = self.get_session_by_user_id(user_id)

            return db_session == session_id

        @staticmethod
        def drop_session(user_id: int) -> None:
            DataBases.CURSOR.execute("""DELETE FROM Sessions WHERE user_id = ?""",
                                     (user_id,))
            DataBases.CONNECTION.commit()

    class NoteBooks:
        def __init__(self) -> None:
            self.create_table()

        @staticmethod
        def create_table():
            DataBases.CURSOR.execute("""CREATE TABLE IF NOT EXISTS NotebooksUserSecrets (
                id INTEGER,
                user_id INTEGER,
                api_key TEXT,
                secret_key TEXT
            )""")

        @staticmethod
        def get_user_secrets(user_id: int) -> tuple[str, str] | None:
            DataBases.CURSOR.execute("""SELECT api_key, secret_key FROM NotebooksUSerSecrets WHERE user_id = ?""",
                                     (user_id,))

            user_secrets = DataBases.CURSOR.fetchone()

            return user_secrets if user_secrets else None

        def does_user_have_secrets(self, user_id: int) -> bool:
            return self.get_user_secrets(user_id) is not None

        def change_user_secrets(self, user_id: int, bingx_api_key: str, bingx_secret_key: str) -> str:
            if not self.does_user_have_secrets(user_id):
                DataBases.CURSOR.execute("""INSERT INTO NotebooksUSerSecrets VALUES (null, ?, ?, ?)""",
                                         (user_id, bingx_api_key, bingx_secret_key))
            else:
                DataBases.CURSOR.execute("""UPDATE NotebooksUSerSecrets SET api_key = ?, secret_key = ? WHERE
                                         user_id = ?""",
                                         (bingx_api_key, bingx_secret_key, user_id))
            DataBases.CONNECTION.commit()

            return "OK"

    class UserCanvases:
        @staticmethod
        def create_user_canvases_db(user_id) -> None:
            DataBases.CURSOR.execute(f"""CREATE TABLE IF NOT EXISTS _{user_id}_canvases (
                note_id INTEGER,
                canvas_id INTEGER,
                description TEXT,
                canvas TEXT,
                is_deleted INTEGER
            )""")
            DataBases.CONNECTION.commit()

        def get_user_content_by_note_id(self, user_id: int, note_id: int, canvas_id: int) -> list:
            self.create_user_canvases_db(user_id)
            DataBases.CURSOR.execute(f"""SELECT * FROM _{user_id}_canvases WHERE note_id = ? AND canvas_id = ?""",
                                     (note_id, canvas_id))
            return DataBases.CURSOR.fetchone()

        def does_user_have_canvas_with_id_in_note(self, user_id: int, note_id: int, canvas_id: int) -> bool:
            return bool(self.get_user_content_by_note_id(user_id, note_id, canvas_id))

        def save_canvas(self, user_id: int, note_id: int, canvas_id: int, canvas_json: str) -> None:
            self.create_user_canvases_db(user_id)
            if self.does_user_have_canvas_with_id_in_note(user_id, note_id, canvas_id):
                DataBases.CURSOR.execute(f"""UPDATE _{user_id}_canvases SET canvas = ? 
                    WHERE note_id = ? AND canvas_id = ?""",
                                         (canvas_json, note_id, canvas_id))
            else:
                DataBases.CURSOR.execute(f"""INSERT INTO _{user_id}_canvases VALUES (?, ?, ?, ?, 0)""",
                                         (note_id, canvas_id, "", canvas_json))

            DataBases.CONNECTION.commit()

        def save_content(self, user_id: int, note_id: int, canvas_id: int, description: str, is_deleted: int) -> None:
            self.create_user_canvases_db(user_id)
            if self.does_user_have_canvas_with_id_in_note(user_id, note_id, canvas_id):
                DataBases.CURSOR.execute(f"""UPDATE _{user_id}_canvases SET description = ?, is_deleted = ? 
                    WHERE note_id = ? AND canvas_id = ?""",
                                         (description, is_deleted, note_id, canvas_id))
            else:
                DataBases.CURSOR.execute(f"""INSERT INTO _{user_id}_canvases VALUES (?, ?, ?, ?, ?)""",
                                         (note_id, canvas_id, description, "", is_deleted))

            DataBases.CONNECTION.commit()

        def get_length_of_note(self, user_id: int, note_id: int) -> int:
            self.create_user_canvases_db(user_id)
            DataBases.CURSOR.execute(f"""SELECT * FROM _{user_id}_canvases WHERE note_id = ?""",
                                     (note_id,))
            return len(DataBases.CURSOR.fetchall())

    class Notes:
        def __init__(self):
            self.create_table()

        @staticmethod
        def create_table():
            DataBases.CURSOR.execute("""CREATE TABLE IF NOT EXISTS Notes (
                user_id INTEGER,
                id INTEGER,
                title TEXT,
                canvases_order TEXT,
                is_deleted INTEGER
            )""")

            DataBases.CONNECTION.commit()

        @staticmethod
        def get_note(user_id, note_id: int) -> list:
            DataBases.CURSOR.execute("""SELECT * FROM Notes WHERE id = ? AND user_id = ?""",
                                     (note_id, user_id))
            return DataBases.CURSOR.fetchone()

        def does_note_exists(self, user_id: int, note_id: int) -> bool:
            return bool(self.get_note(user_id, note_id))

        def save_note(self, user_id: int, note_id: int, title: str, order: str, is_deleted: int):
            if self.does_note_exists(user_id, note_id):
                DataBases.CURSOR.execute("""UPDATE Notes SET title = ?, is_deleted = ?, canvases_order = ? 
                                         WHERE id = ? AND user_id = ?""",
                                     (title, is_deleted, order, note_id, user_id))
            else:
                DataBases.CURSOR.execute("""INSERT INTO Notes VALUES (?, ?, ?, ?, ?)""",
                                         (user_id, note_id, title, order, is_deleted))

            DataBases.CONNECTION.commit()

        @staticmethod
        def get_all_user_notes(user_id: int):
            DataBases.CURSOR.execute("""SELECT id, title, is_deleted FROM Notes WHERE user_id = ?""",
                                     (user_id,))
            return DataBases.CURSOR.fetchall()

        @staticmethod
        def get_last_note_id():
            DataBases.CURSOR.execute("""SELECT MAX(id) FROM Notes""")
            max_note_id = DataBases.CURSOR.fetchone()

            if not max_note_id:
                return 1

            return max_note_id[0]

    class ChatBot:
        def __init__(self):
            self.create_table()

        @staticmethod
        def create_table():
            DataBases.CURSOR.execute("""CREATE TABLE IF NOT EXISTS ChatbotSecrets (
                user_id INTEGER,
                api_key TEXT
            )""")

            DataBases.CONNECTION.commit()


databases = DataBases()
__all__ = ["databases"]

if __name__ == '__main__':
    from os import environ
    from dotenv import load_dotenv

    load_dotenv()

    db = DataBases()
    print(db.users.add_user("1", "6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b"))
    print(db.notebooks.change_user_secrets(1, environ["API_KEY"], environ["SECRET_KEY"]))
    print(db.canvases.create_user_canvases_db(1))
    print(db.canvases.save_canvas(1, 1, 1, '{"data": {}, "zoom": 1, '
                                           '"pan": {"x": 0, "y": 0}}'))
