from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "chave_secreta"

# Banco de dados
def init_db():
    conn = sqlite3.connect("loan_manager.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS clients (
        cpf TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        phone TEXT,
        address TEXT,
        company TEXT,
        emergency_phone TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS loans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cpf TEXT NOT NULL,
        amount REAL,
        interest REAL,
        frequency TEXT,
        installments INTEGER,
        start_date TEXT,
        next_due_date TEXT,
        balance REAL,
        FOREIGN KEY(cpf) REFERENCES clients(cpf)
    )''')
    conn.commit()
    conn.close()

# Rotas
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/clients", methods=["GET", "POST"])
def clients():
    conn = sqlite3.connect("loan_manager.db")
    c = conn.cursor()
    if request.method == "POST":
        cpf = request.form["cpf"].replace(".", "").replace("-", "")
        name = request.form["name"]
        phone = request.form["phone"]
        address = request.form["address"]
        company = request.form["company"]
        emergency_phone = request.form["emergency_phone"]
        try:
            c.execute("INSERT INTO clients (cpf, name, phone, address, company, emergency_phone) VALUES (?, ?, ?, ?, ?, ?)",
                      (cpf, name, phone, address, company, emergency_phone))
            conn.commit()
            flash("Cliente cadastrado com sucesso!", "success")
        except sqlite3.IntegrityError:
            flash("Erro: CPF já cadastrado.", "danger")
    c.execute("SELECT * FROM clients")
    clients = c.fetchall()
    conn.close()
    return render_template("clients.html", clients=clients)

@app.route("/loans", methods=["GET", "POST"])
def loans():
    conn = sqlite3.connect("loan_manager.db")
    c = conn.cursor()
    if request.method == "POST":
        cpf = request.form["cpf"].replace(".", "").replace("-", "")
        amount = float(request.form["amount"])
        interest = float(request.form["interest"])
        frequency = request.form["frequency"]
        installments = int(request.form["installments"])
        start_date = request.form["start_date"]
        next_due_date = request.form["next_due_date"]
        balance = amount
        c.execute("INSERT INTO loans (cpf, amount, interest, frequency, installments, start_date, next_due_date, balance) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                  (cpf, amount, interest, frequency, installments, start_date, next_due_date, balance))
        conn.commit()
        flash("Empréstimo cadastrado com sucesso!", "success")
    c.execute("SELECT * FROM loans")
    loans = c.fetchall()
    conn.close()
    return render_template("loans.html", loans=loans)

@app.route("/reports")
def reports():
    conn = sqlite3.connect("loan_manager.db")
    c = conn.cursor()
    c.execute("SELECT clients.name, loans.amount, loans.interest, loans.installments, loans.start_date, loans.balance FROM loans JOIN clients ON loans.cpf = clients.cpf")
    report = c.fetchall()
    conn.close()
    return render_template("reports.html", report=report)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
