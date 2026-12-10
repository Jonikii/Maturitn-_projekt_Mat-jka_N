-- -------------------------------- 
-- databazove schema, zatim neni pripojeno pred mysql connnector, bude pripojeno v dalsi fazi odevzdavani.
-- ---------------------------------------- 
-- Vytvoreni databaze pokud neexistuje, pouziti teto databaze

PRAGMA foreign_keys = ON;

-- 1. TAB: uzivatel
-- Uchovava prihlasovaci udaje pri registraci.
CREATE TABLE IF NOT EXISTS uzivatel (
    id_uzivatele INTEGER PRIMARY KEY AUTOINCREMENT,
    uzivatelske_jmeno VARCHAR(50) NOT NULL UNIQUE,
    heslo_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    datum_registrace DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. TAB: hra_relace
-- Zaznam jednotlivych her 1:N s tabulkou uzivatel
CREATE TABLE IF NOT EXISTS hra_relace (
    id_relace INTEGER PRIMARY KEY AUTOINCREMENT,
    id_uzivatele INTEGER NOT NULL,
    dosazene_skore INT NOT NULL DEFAULT 0,
    datum_odehrani DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_uzivatele) REFERENCES uzivatel(id_uzivatele) ON DELETE CASCADE
);

-- 3. TAB: uspech
-- Uspechy za dosazeni urciteho skore
CREATE TABLE IF NOT EXISTS uspech (
    id_uspechu INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev VARCHAR(100) NOT NULL UNIQUE,
    potrebne_skore INT NOT NULL
);

-- 4. TAB: dokonceny_uspech
-- Tabulka pro vztah M:N uzivatel - uspech
CREATE TABLE IF NOT EXISTS dokonceny_uspech (
    id_uzivatele INTEGER NOT NULL,
    id_uspechu INTEGER NOT NULL,
    datum_ziskani DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_uzivatele, id_uspechu),
    FOREIGN KEY (id_uzivatele) REFERENCES uzivatel(id_uzivatele) ON DELETE CASCADE,
    FOREIGN KEY (id_uspechu) REFERENCES uspech(id_uspechu) ON DELETE CASCADE
);