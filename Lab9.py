from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///hardware.db"
db = SQLAlchemy(app)

class Hardware(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hardware_part = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
 
def format_price(value):
    return f"{value:,}".replace(",", " ")

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        hardware_part = request.form.get("hardware_part")
        price = request.form.get("price")

        if hardware_part and price:
            hardware_part = hardware_part.strip()
            if hardware_part:
                try:
                    price = int(price)
                    if price >= 0:
                        db.session.add(Hardware(hardware_part=hardware_part, price=price))
                        db.session.commit()

                except ValueError:
                    pass

            return redirect(url_for("index"))

    items = Hardware.query.all()
    items_for_page = [{"hardware_part": item.hardware_part, "price": format_price(item.price)} for item in items]
    total_price = format_price(sum(item.price for item in items))

    return render_template(
        "index.html",
        items=items_for_page,
        total_price=total_price
    )

@app.route("/clear", methods=["POST"])
def clear():
    Hardware.query.delete()
    db.session.commit()
    return redirect(url_for("index"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)