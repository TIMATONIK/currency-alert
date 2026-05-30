import os
import json
import requests

RATES_FILE = "last_rate.json"
CBR_URL = "https://www.cbr-xml-daily.ru/daily_json.js"


def get_rates() -> dict:
    response = requests.get(CBR_URL, timeout=10)
    response.raise_for_status()
    data = response.json()
    return {
        "USD": data["Valute"]["USD"]["Value"],
        "EUR": data["Valute"]["EUR"]["Value"],
    }


def load_last_rates() -> dict | None:
    if not os.path.exists(RATES_FILE):
        return None
    with open(RATES_FILE, "r") as f:
        return json.load(f)


def save_rates(rates: dict) -> None:
    with open(RATES_FILE, "w") as f:
        json.dump(rates, f)


def check_alert(old: dict, new: dict, threshold: float) -> list[str]:
    alerts = []
    for currency in ("USD", "EUR"):
        old_val = old[currency]
        new_val = new[currency]
        if old_val == 0:
            continue
        change = abs(new_val - old_val) / old_val * 100
        if change >= threshold:
            direction = "выросл" if new_val > old_val else "упал"
            alerts.append(
                f"{currency} {direction}а на {change:.2f}%: {old_val:.4f} → {new_val:.4f}"
            )
    return alerts


def send_telegram(message: str, token: str, chat_id: str) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message}
    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()


def main() -> None:
    threshold = float(os.environ.get("THRESHOLD", "1.0"))
    token = os.environ["TELEGRAM_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]

    current_rates = get_rates()
    last_rates = load_last_rates()

    if last_rates:
        alerts = check_alert(last_rates, current_rates, threshold)
        for alert in alerts:
            print(f"ALERT: {alert}")
            send_telegram(alert, token, chat_id)
        if not alerts:
            print("Изменений выше порога нет.")
    else:
        print("Предыдущих данных нет, сохраняем текущие курсы.")

    save_rates(current_rates)
    print(f"Сохранены курсы: USD={current_rates['USD']}, EUR={current_rates['EUR']}")


if __name__ == "__main__":
    main()
