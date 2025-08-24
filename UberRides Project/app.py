from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import uuid

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"

if not os.path.exists("uploads"):
    os.makedirs("uploads")

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "file" not in request.files:
            return redirect(request.url)

        file = request.files["file"]
        if file.filename == "":
            return redirect(request.url)

        if file:
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filepath)
            return redirect(url_for("analysis", filename=file.filename))

    return render_template("index.html")


@app.route("/analysis/<filename>")
def analysis(filename):
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    df = pd.read_csv(filepath)

    # --- Preprocessing ---
    df['PURPOSE'].fillna("NOT", inplace=True)
    df['START_DATE'] = pd.to_datetime(df['START_DATE'], errors='coerce')
    df['END_DATE'] = pd.to_datetime(df['END_DATE'], errors='coerce')
    df.dropna(inplace=True)
    df.drop_duplicates(inplace=True)

    # --- Plots Directory ---
    plot_dir = "static/plots"
    if not os.path.exists(plot_dir):
        os.makedirs(plot_dir)

    # 1️⃣ Countplot for Category and Purpose
    plt.figure(figsize=(10,5))
    sns.countplot(df['CATEGORY'])
    plt.savefig(f"{plot_dir}/category.png")
    plt.close()

    plt.figure(figsize=(10,5))
    sns.countplot(df['PURPOSE'])
    plt.xticks(rotation=90)
    plt.savefig(f"{plot_dir}/purpose.png")
    plt.close()

    # 2️⃣ Time Analysis
    df['hour'] = pd.DatetimeIndex(df['START_DATE']).hour
    df['day-night'] = pd.cut(x=df['hour'], bins=[0,10,15,19,24],
                             labels=['Morning','Afternoon','Evening','Night'])
    sns.countplot(df['day-night'])
    plt.savefig(f"{plot_dir}/time.png")
    plt.close()

    # 3️⃣ Correlation Heatmap
    numeric_df = df.select_dtypes(include=['number'])
    plt.figure(figsize=(10,6))
    sns.heatmap(numeric_df.corr(), cmap="BrBG", annot=True)
    plt.savefig(f"{plot_dir}/heatmap.png")
    plt.close()

    return render_template("analysis.html", filename=filename)
    

if __name__ == "__main__":
    app.run(debug=True)