"""Catat Hutang - aplikasi pencatat hutang-piutang antar teman.
Stack: Python (Flask) + Supabase (PostgreSQL)."""
import os
from datetime import date

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
from supabase import create_client

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret")
db = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])
TABLE = "debts"


def rupiah(n):
    return "Rp " + f"{int(n):,}".replace(",", ".")


app.jinja_env.filters["rupiah"] = rupiah


@app.route("/")
def index():
    show = request.args.get("show", "aktif")  # aktif | lunas | semua
    q = db.table(TABLE).select("*").order("is_paid").order("due_date", nullsfirst=False)
    rows = q.execute().data or []

    active = [r for r in rows if not r["is_paid"]]
    total_hutang = sum(r["amount"] for r in active if r["direction"] == "hutang")
    total_piutang = sum(r["amount"] for r in active if r["direction"] == "piutang")

    if show == "aktif":
        rows = active
    elif show == "lunas":
        rows = [r for r in rows if r["is_paid"]]

    today = date.today().isoformat()
    for r in rows:
        r["late"] = bool(r["due_date"]) and not r["is_paid"] and r["due_date"] < today

    return render_template(
        "index.html",
        rows=rows,
        show=show,
        total_hutang=total_hutang,
        total_piutang=total_piutang,
        saldo=total_piutang - total_hutang,
    )


@app.post("/tambah")
def tambah():
    person = request.form.get("person", "").strip()
    direction = request.form.get("direction")
    try:
        amount = int(request.form.get("amount", "0"))
    except ValueError:
        amount = 0

    if not person or direction not in ("hutang", "piutang") or amount <= 0:
        flash("Isi nama teman, jenis, dan nominal lebih dari 0.", "error")
        return redirect(url_for("index"))

    db.table(TABLE).insert(
        {
            "person": person,
            "direction": direction,
            "amount": amount,
            "note": request.form.get("note", "").strip(),
            "due_date": request.form.get("due_date") or None,
        }
    ).execute()
    flash("Catatan disimpan.", "ok")
    return redirect(url_for("index"))


@app.post("/lunas/<int:debt_id>")
def lunas(debt_id):
    row = db.table(TABLE).select("is_paid").eq("id", debt_id).single().execute().data
    db.table(TABLE).update({"is_paid": not row["is_paid"]}).eq("id", debt_id).execute()
    flash("Status diperbarui.", "ok")
    return redirect(request.referrer or url_for("index"))


@app.post("/hapus/<int:debt_id>")
def hapus(debt_id):
    db.table(TABLE).delete().eq("id", debt_id).execute()
    flash("Catatan dihapus.", "ok")
    return redirect(request.referrer or url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
