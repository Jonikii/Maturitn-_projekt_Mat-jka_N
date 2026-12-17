import sys
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, session

# Pridani cesty k GAMEFILES, abychom mohli pouzit database.py
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR / "GAMEFILES"))

from database import init_db, registruj_hrace, over_prihlaseni, nacti_zebricek

app = Flask(__name__)
app.secret_key = "tajny_klic_out_of_ram"  # nutne pro session (prihlaseni na webu)
init_db()


# domovska stranka
@app.route('/')
def home():
    """Hlavni domovská stranka (Home)."""
    return render_template("indexhome.html")


# registrace
@app.route('/register', methods=["GET", "POST"])
def register():
    """Zobrazi a zpracuje registracni formular."""
    error = None

    if request.method == "POST":
        jmeno = request.form.get("username", "")
        heslo = request.form.get("password", "")

        uspech, zprava = registruj_hrace(jmeno, heslo)
        if uspech:
            return redirect(url_for("login"))
        else:
            error = zprava

    return render_template("register.html", error=error)


# prihlaseni
@app.route('/login', methods=["GET", "POST"])
def login():
    """Zobrazi a zpracuje prihlasovaci formular."""
    error = None

    if request.method == "POST":
        jmeno = request.form.get("username", "")
        heslo = request.form.get("password", "")

        if over_prihlaseni(jmeno, heslo):
            session["user"] = jmeno
            return redirect(url_for("leaderboard"))
        else:
            error = "Spatne uzivatelske jmeno nebo heslo."

    return render_template("login.html", error=error)


# pri odhlaseni vymazani session a presmerovani na home
@app.route('/logout')
def logout():
    """Odhlasi uzivatele a presmeruje na domovskou stranku."""
    session.pop("user", None)
    return redirect(url_for("home"))


# tabulka vysledku s realnymi daty z databaze
@app.route('/leaderboard')
def leaderboard():
    """Zobrazi zebricek vysledku primo z SQLite databaze."""
    raw_data = nacti_zebricek(limit=100)  # [(jmeno, skore, datum), ...]

    # Seskupeni vsech her podle hrace pro dropdown
    all_scores = {}
    for jmeno, skore, datum in raw_data:
        all_scores.setdefault(jmeno, []).append((skore, datum))

    # Vytvoreni hlavni tabulky: (jmeno, nejlepsi_skore, pocet_her)
    scores = [
        (jmeno, max(s for s, _ in hry), len(hry))
        for jmeno, hry in all_scores.items()
    ]
    # Serazeni podle nejlepsiho skore sestupne
    scores.sort(key=lambda x: x[1], reverse=True)

    return render_template(
        "leaderboard.html",
        scores=scores,
        all_scores=all_scores,
        error=None
    )


# stranka o hre
@app.route('/about')
def about():
    """Stranka O hre."""
    return render_template("about.html")


# kontakty
@app.route('/contact')
def contact():
    """Stranka Kontakty."""
    return render_template("contact.html")


# spusteni webu a debugovani
if __name__ == '__main__':
    app.run(debug=True)