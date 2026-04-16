# =========================
# IMPORTACIONES
# =========================
from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy

# =========================
# CONFIGURACIÓN APP
# =========================
app = Flask(__name__)
app.secret_key = 'my_top_secret_123'  # OBLIGATORIO KODLAND

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diary.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =========================
# MODELOS
# =========================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(200), nullable=False)

class Card(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    subtitle = db.Column(db.String(300), nullable=False)
    text = db.Column(db.Text, nullable=False)
    user_email = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f"<Card {self.id}>"

# =========================
# CREAR BASE DE DATOS
# =========================
with app.app_context():
    db.create_all()

# =========================
# LOGIN (KODLAND)
# =========================
@app.route("/", methods=["GET", "POST"])
def login():
    error = ""

    if request.method == "POST":
        form_login = request.form["email"]
        form_password = request.form["password"]

        users_db = User.query.all()  # 👈 pedido por Kodland

        for user in users_db:
            if form_login == user.email and form_password == user.password:
                session["user_email"] = user.email
                return redirect("/index")

        error = "Nombre de usuario o contraseña incorrectos"

    return render_template("login.html", error=error)

# =========================
# REGISTRO
# =========================
@app.route("/reg", methods=["GET", "POST"])
def reg():
    error = ""

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if User.query.filter_by(email=email).first():
            error = "Este correo ya existe"
            return render_template("registration.html", error=error)

        user = User(email=email, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect("/")

    return render_template("registration.html", error=error)

# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# =========================
# INDEX
# =========================
@app.route("/index")
def index():
    email = session.get("user_email")
    if not email:
        return redirect("/")

    cards = Card.query.filter_by(user_email=email).all()
    return render_template("index.html", cards=cards)

# =========================
# VER TARJETA
# =========================
@app.route("/card/<int:id>")
def card(id):
    card = Card.query.get_or_404(id)

    if card.user_email != session.get("user_email"):
        return redirect("/index")

    return render_template("card.html", card=card)

# =========================
# CREAR TARJETA
# =========================
@app.route("/create")
def create():
    if "user_email" not in session:
        return redirect("/")
    return render_template("create_card.html")

@app.route("/form_create", methods=["POST"])
def form_create():
    email = session.get("user_email")
    if not email:
        return redirect("/")

    title = request.form["title"]
    subtitle = request.form["subtitle"]
    text = request.form["text"]

    card = Card(
        title=title,
        subtitle=subtitle,
        text=text,
        user_email=email
    )

    db.session.add(card)
    db.session.commit()

    return redirect("/index")

# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)
