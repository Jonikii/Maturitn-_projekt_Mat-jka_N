import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash

# Cesta k tve skutecne databazi v matejka/DATABAZE/database.db
DB_PATH = Path(__file__).resolve().parent.parent / "DATABAZE" / "database.db"


def get_connection() -> sqlite3.Connection:
    """Vytvori a vrati pripojeni k SQLite databazi."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Zapnuti kontroly cizich klicu podle schema.sql
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    """Overi, ze tabulky existuji (pouziva tve schema.sql)."""
    schema_path = DB_PATH.parent / "schema.sql"
    if schema_path.exists():
        with get_connection() as conn:
            conn.executescript(schema_path.read_text(encoding="utf-8"))
            conn.commit()


def registruj_hrace(uzivatelske_jmeno: str, heslo: str) -> tuple[bool, str]:
    """Vytvori novy ucet v tabulce uzivatel se zahashovanym heslem."""
    jmeno = uzivatelske_jmeno.strip()

    if len(jmeno) < 3:
        return False, "Uzivatelske jmeno musi mit alespon 3 znaky."
    if len(heslo) < 4:
        return False, "Heslo musi mit alespon 4 znaky."

    heslo_hash = generate_password_hash(heslo)
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO uzivatel (uzivatelske_jmeno, heslo_hash)
                VALUES (?, ?)
                """,
                (jmeno, heslo_hash),
            )
            conn.commit()
        return True, "Registrace uspesna!"
    except sqlite3.IntegrityError:
        return False, "Uzivatelske jmeno uz existuje."
    except sqlite3.Error as e:
        return False, f"Chyba databaze: {e}"


def over_prihlaseni(uzivatelske_jmeno: str, heslo: str) -> bool:
    """Overi prihlaseni hrace oproti tabulce uzivatel."""
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT heslo_hash FROM uzivatel WHERE uzivatelske_jmeno = ?",
                (uzivatelske_jmeno.strip(),),
            )
            row = cursor.fetchone()
            if row is None:
                return False
            return check_password_hash(row["heslo_hash"], heslo)
    except sqlite3.Error:
        return False


def uloz_skore(uzivatelske_jmeno: str, skore: int) -> None:
    """Ulozi dosazene skore do tabulky hra_relace a zkontroluje uspechy."""
    try:
        with get_connection() as conn:
            cursor = conn.cursor()

            # Najdi ID uzivatele podle jmena
            cursor.execute(
                "SELECT id_uzivatele FROM uzivatel WHERE uzivatelske_jmeno = ?",
                (uzivatelske_jmeno.strip(),),
            )
            row = cursor.fetchone()
            if row is None:
                print(f"[DB] Uzivatel '{uzivatelske_jmeno}' nenalezen, skore neulozeno.")
                return

            id_uzivatele = row["id_uzivatele"]

            # Ulozeni vysledku do hra_relace
            cursor.execute(
                "INSERT INTO hra_relace (id_uzivatele, dosazene_skore) VALUES (?, ?)",
                (id_uzivatele, int(skore)),
            )

            # Automaticke udeleni uspechu, pokud hrac dosahl potrebneho skore
            cursor.execute(
                "SELECT id_uspechu FROM uspech WHERE potrebne_skore <= ?",
                (int(skore),),
            )
            for uspech in cursor.fetchall():
                cursor.execute(
                    """
                    INSERT OR IGNORE INTO dokonceny_uspech (id_uzivatele, id_uspechu)
                    VALUES (?, ?)
                    """,
                    (id_uzivatele, uspech["id_uspechu"]),
                )

            conn.commit()
    except sqlite3.Error as e:
        print(f"[DB CHYBA] Nepodarilo se ulozit skore: {e}")


def nacti_zebricek(limit: int = 10) -> list[tuple[str, int, str]]:
    """Vrati nejlepsi vysledky (JOIN pres uzivatel a hra_relace)."""
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT u.uzivatelske_jmeno, h.dosazene_skore, h.datum_odehrani
                FROM hra_relace h
                JOIN uzivatel u ON h.id_uzivatele = u.id_uzivatele
                WHERE h.dosazene_skore > 0
                ORDER BY h.dosazene_skore DESC
                LIMIT ?
                """,
                (limit,),
            )
            return [
                (r["uzivatelske_jmeno"], r["dosazene_skore"], r["datum_odehrani"])
                for r in cursor.fetchall()
            ]
    except sqlite3.Error as e:
        print(f"[DB CHYBA] Nepodarilo se nacist zebricek: {e}")
        return []


if __name__ == "__main__":
    init_db()
    print("Databaze:", DB_PATH)
    print("Zebricek:", nacti_zebricek())