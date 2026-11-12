import os
import sqlite3
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import ListProperty
from kivy.uix.boxlayout import BoxLayout


class MyList(BoxLayout):
    label_value = ListProperty([])

    def __init__(self, **kw):
        super().__init__(**kw)


class AddLocationForm(BoxLayout):
    pass


class SomeApp(App):
    cities = ListProperty([
        "Биробиджан",
        "Хабаровск",
        "Владивосток",
        "Москва",
        "Санкт-Петербург",
        "Новосибирск",
        "Екатеринбург",
        "Казань",
        "Нижний Новгород",
        "Челябинск",
    ])

    def build(self):
        self.title = "Location Search"
        self.init_db()
        kv_path = os.path.join(os.path.dirname(__file__), "SomeApp.kv")
        root_widget = Builder.load_file(kv_path)
        Clock.schedule_once(self.load_history)
        return root_widget

    def init_db(self):
        db_path = os.path.join(self.user_data_dir, "search_history.db")
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT UNIQUE
            )
        """)
        self.conn.commit()

    def load_history(self, dt=None):
        self.cursor.execute(
            "SELECT query FROM history ORDER BY id DESC LIMIT 5"
        )
        rows = self.cursor.fetchall()
        self.root.ids.history_list.label_value = [row[0] for row in rows]

    def search_location(self, text):
        cleaned_text = text.strip()
        if not cleaned_text:
            results = self.cities
        else:
            results = [
                city
                for city in self.cities
                if cleaned_text.lower() in city.lower()
            ]
        self.root.ids.my_list.label_value = results[:5]

        if cleaned_text:
            try:
                self.cursor.execute(
                    "INSERT OR REPLACE INTO history (query) VALUES (?)",
                    (cleaned_text,),
                )
                self.conn.commit()
            except sqlite3.Error:
                pass
            self.load_history()

    def set_current_location(self):
        self.root.ids.my_list.label_value = ["Биробиджан"]

    def on_stop(self):
        if hasattr(self, "conn"):
            self.conn.close()


if __name__ == "__main__":
    SomeApp().run()
