from datetime import datetime, timedelta
from flask import Flask, render_template, request

app = Flask(__name__)

def parse_time(s: str) -> datetime:
    # verwacht "HH:MM"
    return datetime.strptime(s, "%H:%M")

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        try:
            start = parse_time(request.form["start_time"])
            end = parse_time(request.form["end_time"])

            # als eindtijd "kleiner" is dan starttijd -> over middernacht
            if end <= start:
                end = end + timedelta(days=1)

            break_minutes = int(request.form.get("break_minutes", "0") or "0")
            km = float(request.form.get("kilometers", "0") or "0")
            km_rate = float(request.form.get("km_rate", "0") or "0")

            hourly_rate_raw = request.form.get("hourly_rate", "").strip()
            hourly_rate = float(hourly_rate_raw) if hourly_rate_raw else None

            surcharge_raw = request.form.get("surcharge_pct", "").strip()
            surcharge_pct = float(surcharge_raw) if surcharge_raw else 0.0

            total_minutes = int((end - start).total_seconds() // 60)
            net_minutes = max(0, total_minutes - break_minutes)
            net_hours = net_minutes / 60.0

            hours_amount = (net_hours * hourly_rate) if hourly_rate is not None else None
            km_amount = km * km_rate
            surcharge_amount = (hours_amount * (surcharge_pct / 100.0)) if hours_amount is not None else None

            total_amount = None
            if hours_amount is not None:
                total_amount = hours_amount + km_amount + (surcharge_amount or 0)

            result = {
                "total_minutes": total_minutes,
                "net_minutes": net_minutes,
                "net_hours": net_hours,
                "km_amount": km_amount,
                "hours_amount": hours_amount,
                "surcharge_amount": surcharge_amount,
                "total_amount": total_amount,
            }

        except Exception as e:
            error = f"Er ging iets mis met je invoer. Check tijden/velden. (details: {e})"

    return render_template("index.html", result=result, error=error)

if __name__ == "__main__":
    app.run(debug=True)