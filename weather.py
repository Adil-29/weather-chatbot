import json
from pathlib import Path


def load_weather(data_dir):
    """Return {city: [day, ...]} from the Weather Tracker's JSON files."""
    cities = {}
    for path in sorted(Path(data_dir).glob("*.json")):
        data = json.loads(path.read_text())
        cities[data["city"]] = data["days"]
    if not cities:
        raise FileNotFoundError(f"No weather JSON files in {data_dir}. Run the Weather Tracker first.")
    return cities


def build_context(cities):
    """Compact data for the LLM. Totals are computed here so it need not add them."""
    lines = []
    for city, days in cities.items():
        temps = [d["temperature_c"] for d in days if d["temperature_c"] is not None]
        rain = [d["rain_mm"] for d in days if d["rain_mm"] is not None]
        average = f"{sum(temps) / len(temps):.1f}" if temps else "unknown"
        lines.append(f"\n{city} ({days[0]['date']} to {days[-1]['date']}): "
                     f"total rain {sum(rain):.1f} mm, rainy days {sum(r > 0 for r in rain)}, "
                     f"average temperature {average} C")
        lines.append("date,temp_c,rain_mm")
        lines += [f"{d['date']},{d['temperature_c']},{d['rain_mm']}" for d in days]
    return "\n".join(lines)
