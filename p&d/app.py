from database import init_db
from flask import Flask, render_template, request, jsonify
from supply_chain import SupplyChain

app = Flask(__name__)
sc = SupplyChain()

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/producer")
def producer():
    return render_template("producer.html")

@app.route("/consumer")
def consumer():
    return render_template("consumer.html")

@app.route("/produce", methods=["POST"])
def produce():
    result = sc.produce(
        request.form["item"],
        int(request.form["quantity"])
    )
    return jsonify({"success": result})

@app.route("/move", methods=["POST"])
def move():
    result = sc.move_to_warehouse(
        request.form["warehouse"],
        request.form["item"],
        int(request.form["quantity"])
    )
    return jsonify({"success": result})

@app.route("/consume", methods=["POST"])
def consume():
    result = sc.consume(
        request.form["branch"],
        request.form["item"],
        int(request.form["quantity"])
    )
    return jsonify({"success": result})

@app.route("/status")
def status():
    return jsonify(sc.get_status())

if __name__ == "__main__":
    init_db()
    app.run(debug=True)