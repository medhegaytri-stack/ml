# from flask import Flask, render_template, request, jsonify
# import pickle
# import numpy as np
# import pandas as pd
# import warnings
# warnings.filterwarnings("ignore")
# app = Flask(__name__)

# # ================= EXISTING CODE (UNCHANGED) =================

# # ✅ Load your trained model (NO CHANGE)
# loaded = pickle.load(open("model.pkl", "rb"))

# if isinstance(loaded, tuple):
#     model, columns = loaded
# else:
#     model = loaded
#     columns = ["Age", "income", "spending", "credit", "experience", "loan_amount"]

# print("✅ Model Loaded")


# # ================= NEW IMPROVEMENTS =================

# # 🔥 Health check route (useful for testing / deployment)
# @app.route("/health")
# def health():
#     return jsonify({"status": "running"})


# # 🔥 Debug route (to verify model inputs)
# @app.route("/debug", methods=["POST"])
# def debug():
#     try:
#         data = request.get_json()
#         return jsonify({
#             "received_data": data,
#             "expected_columns": columns
#         })
#     except Exception as e:
#         return jsonify({"error": str(e)})


# # ================= EXISTING ROUTES =================

# # ✅ Home page
# @app.route("/")
# def home():
#     return render_template("index.html")


# # ✅ Prediction
# @app.route("/predict", methods=["POST"])
# def predict():
#     try:
#         data = request.get_json()

#         # 🔥 Input validation (NEW)
#         required_fields = ["Age", "income", "spending", "credit", "experience", "loan_amount"]
#         for field in required_fields:
#             if field not in data:
#                 return jsonify({"error": f"Missing field: {field}"})

#         values = [
#             int(data["Age"]),
#             int(data["income"]),
#             int(data["spending"]),
#             int(data["credit"]),
#             int(data["experience"]),
#             int(data["loan_amount"])
#         ]

#         features = np.array([values])

#         prediction = model.predict(features)[0]
#         probability = model.predict_proba(features)[0][1]

#         # 🔥 Extra response data (NEW)
#         response = {
#             "result": "Approved ✅" if prediction == 1 else "Rejected ❌",
#             "confidence": round(probability * 100, 2),
#             "raw_prediction": int(prediction),
#             "input_values": values
#         }

#         return jsonify(response)

#     except Exception as e:
#         return jsonify({"error": str(e)})


# # ✅ CSV Upload
# @app.route("/upload", methods=["POST"])
# def upload():
#     try:
#         file = request.files["file"]

#         # 🔥 File validation (NEW)
#         if file.filename == "":
#             return jsonify({"error": "No file selected"})

#         df = pd.read_csv(file)

#         # 🔥 Column check (NEW)
#         missing_cols = [col for col in columns if col not in df.columns]
#         if missing_cols:
#             return jsonify({"error": f"Missing columns: {missing_cols}"})

#         df = df[columns]

#         df["Prediction"] = model.predict(df)
#         df["Confidence"] = model.predict_proba(df)[:, 1]

#         # 🔥 Convert prediction labels (NEW)
#         df["Prediction"] = df["Prediction"].apply(
#             lambda x: "Approved" if x == 1 else "Rejected"
#         )

#         return df.to_json(orient="records")

#     except Exception as e:
#         return jsonify({"error": str(e)})


# # ================= RUN APP =================

# if __name__ == "__main__":
#     app.run(debug=True)
from flask import Flask, render_template, request, jsonify
import pickle
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")

# 🔹 NEW IMPORT (Database)
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# 🔹 DATABASE CONFIG (NEW)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///predictions.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ================= EXISTING CODE (UNCHANGED) =================

# ✅ Load your trained model (NO CHANGE)
loaded = pickle.load(open("model.pkl", "rb"))

if isinstance(loaded, tuple):
    model, columns = loaded
else:
    model = loaded
    columns = ["Age", "income", "spending", "credit", "experience", "loan_amount"]

print("✅ Model Loaded")

# ================= DATABASE TABLE (NEW) =================

class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    age = db.Column(db.Integer)
    income = db.Column(db.Integer)
    spending = db.Column(db.Integer)
    credit = db.Column(db.Integer)
    experience = db.Column(db.Integer)
    loan_amount = db.Column(db.Integer)
    result = db.Column(db.String(50))
    confidence = db.Column(db.Float)

# ================= NEW IMPROVEMENTS =================

@app.route("/health")
def health():
    return jsonify({"status": "running"})


@app.route("/debug", methods=["POST"])
def debug():
    try:
        data = request.get_json()
        return jsonify({
            "received_data": data,
            "expected_columns": columns
        })
    except Exception as e:
        return jsonify({"error": str(e)})

# ================= EXISTING ROUTES =================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()

        required_fields = ["Age", "income", "spending", "credit", "experience", "loan_amount"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing field: {field}"})

        values = [
            int(data["Age"]),
            int(data["income"]),
            int(data["spending"]),
            int(data["credit"]),
            int(data["experience"]),
            int(data["loan_amount"])
        ]

        features = np.array([values])

        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0][1]

        # 🔹 SAVE DATA TO DATABASE (NEW)
        new_entry = Prediction(
            age=values[0],
            income=values[1],
            spending=values[2],
            credit=values[3],
            experience=values[4],
            loan_amount=values[5],
            result="Approved" if prediction == 1 else "Rejected",
            confidence=float(probability)
        )

        db.session.add(new_entry)
        db.session.commit()

        response = {
            "result": "Approved ✅" if prediction == 1 else "Rejected ❌",
            "confidence": round(probability * 100, 2),
            "raw_prediction": int(prediction),
            "input_values": values
        }

        return jsonify(response)

    except Exception as e:
        return jsonify({"error": str(e)})


@app.route("/upload", methods=["POST"])
def upload():
    try:
        file = request.files["file"]

        if file.filename == "":
            return jsonify({"error": "No file selected"})

        df = pd.read_csv(file)

        missing_cols = [col for col in columns if col not in df.columns]
        if missing_cols:
            return jsonify({"error": f"Missing columns: {missing_cols}"})

        df = df[columns]

        df["Prediction"] = model.predict(df)
        df["Confidence"] = model.predict_proba(df)[:, 1]

        df["Prediction"] = df["Prediction"].apply(
            lambda x: "Approved" if x == 1 else "Rejected"
        )

        return df.to_json(orient="records")

    except Exception as e:
        return jsonify({"error": str(e)})

# ================= CREATE DATABASE =================

with app.app_context():
    db.create_all()

# ================= RUN APP =================

if __name__ == "__main__":
    app.run(debug=True)