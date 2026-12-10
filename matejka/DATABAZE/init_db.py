import sqlite3  # knihovna sqlite3 pro databaze
import os       # knihovna pro práci s cestammi a soubory

# cesta k souboru init_db.py, ze ktereo se spousti init skrpt databaze
base_dir = os.path.dirname(os.path.abspath(__file__))

# Sestavení cest k souboru datavaze.db a schema.sql z ktereho cerpa
db_path = os.path.join(base_dir, "database.db")
schema_path = os.path.join(base_dir, "schema.sql")

# Pripojeni k databazi (pokud neestuje vytvori se)
conn = sqlite3.connect(db_path)

# Otevreeni schema.sql a spousteni vsech tabulek co tam jsou
with open(schema_path, "r", encoding="utf-8") as f:
    conn.executescript(f.read())

# test zda tabulky existuji a ulozeni do promenne - vypis  do termianlu
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tabulky = [row[0] for row in cursor.fetchall()]

# ulozeni a uzavreni spojeni
conn.commit()
conn.close()

# vypis testu
print("Databáze byla úspěšně vytvořena:", db_path)
print("Vytvořené tabulky:", tabulky)
