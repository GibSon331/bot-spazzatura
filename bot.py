
import json
import os
import random
import urllib.request
import urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo

FILE = "turni.json"
TZ = ZoneInfo("Europe/Rome")

TOPICS = {
    "Pepejazy": "NTFY_PEPEJAZY",
    "Alphio": "NTFY_ALPHIO",
    "SurrealP": "NTFY_SURREALP",
    "QuatteoMattroxci": "NTFY_QUATTEOMATTROXCI",
    "Indipendensday": "NTFY_INDEPENDENSDAY"
}

def main():
    now = datetime.now(TZ)

    # GitHub esegue il controllo in due possibili orari UTC
    # per gestire automaticamente ora solare e legale.
    if now.hour != 20:
        print("Non sono ancora le 20:00 in Italia.")
        return

    with open(FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    today = now.date().isoformat()

    if data.get("ultimo_giorno") == today:
        print("Turno già assegnato oggi.")
        return

    names = data["coinquilini"]
    completed = data.get("turni_completati", [])

    # Quando tutti hanno fatto il turno, ricomincia.
    if len(completed) >= len(names):
        completed = []

    available = [n for n in names if n not in completed]

    if not available:
        completed = []
        available = names[:]

    selected = random.choice(available)

    topic = os.environ.get(TOPICS[selected])

    if not topic:
        raise RuntimeError(f"Topic mancante per {selected}")

    message = (
        f"🚮 EnricoPapio!!\n\n"
        f"Oggi tocca a {selected} portare fuori la spazzatoora.\n\n"
        f"ti piace il babio? ;)"
    )

    url = "https://ntfy.sh/" + urllib.parse.quote(topic, safe="")

    request = urllib.request.Request(
        url,
        data=message.encode("utf-8"),
        headers={
            "Title": "BOT SPAZZATURA",
            "Priority": "high",
            "Tags": "wastebasket"
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status not in (200, 201):
            raise RuntimeError("Invio notifica non riuscito")

    completed.append(selected)

    data["turni_completati"] = completed
    data["ultimo_giorno"] = today

    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Turno assegnato a: {selected}")

if __name__ == "__main__":
    main()
