
from flask import Flask, render_template, request, redirect, session
import sqlite3, os

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "groundnut_pro"

DB = "database.db"

def db():
    return sqlite3.connect(DB)

@app.before_request
def init_cart():
    session.setdefault("cart", {})

@app.route("/", methods=["GET","POST"])
def login():
    if request.method=="POST":
        con=db(); cur=con.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?",
                    (request.form["username"],request.form["password"]))
        if cur.fetchone():
            session["user"]=request.form["username"]
            return redirect("/home")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        con=db(); cur=con.cursor()
        cur.execute("INSERT INTO users VALUES (?,?,?,?)",
            (request.form["name"],request.form["email"],
             request.form["username"],request.form["password"]))
        con.commit(); con.close()
        return redirect("/")
    return render_template("register.html")

@app.route("/home")
def home():
    return render_template("home.html")

@app.route("/types")
def types():
    return render_template("types.html")

@app.route("/products")
def products():
    con=db(); cur=con.cursor()
    cur.execute("SELECT * FROM products")
    data=cur.fetchall(); con.close()
    return render_template("products.html", products=data)

@app.route("/add/<int:pid>")
def add(pid):
    cart=session["cart"]
    cart[str(pid)] = cart.get(str(pid),0)+1
    session["cart"]=cart
    return redirect("/cart")

@app.route("/cart")
def cart():
    con=db(); cur=con.cursor()
    items=[]; total=0
    for pid,qty in session["cart"].items():
        cur.execute("SELECT * FROM products WHERE id=?", (pid,))
        p=cur.fetchone()
        if p:
            sub=p[2]*qty
            total+=sub
            items.append((p,qty,sub))
    con.close()
    return render_template("cart.html", items=items, total=total)

@app.route("/order")
def order():
    session["cart"]={}
    return render_template("success.html")

if __name__=="__main__":
    if not os.path.exists(DB):
        con=db(); cur=con.cursor()
        cur.execute("CREATE TABLE users(name TEXT,email TEXT,username TEXT,password TEXT)")
        cur.execute("CREATE TABLE products(id INTEGER PRIMARY KEY,name TEXT,price INT,image TEXT)")
        cur.executemany("INSERT INTO products(name,price,image) VALUES (?,?,?)",[
            ("Groundnut Oil",220,"oil.jpg"),
            ("Roasted Peanuts",140,"peanuts.jpg"),
            ("Peanut Butter",180,"butter.jpg"),
            ("Groundnut Chikki",120,"chikki.jpg"),
            ("Raw Groundnuts",160,"raw.jpg")
        ])
        con.commit(); con.close()
    app.run(debug=True)
