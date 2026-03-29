"""
SkyLink API — Airport Departure/Arrival Board
Displays a formatted departure or arrival board for any airport.

Usage:
  python departure_board.py --key YOUR_KEY --icao EGLL
  python departure_board.py --key YOUR_KEY --icao KJFK --type arrivals
  python departure_board.py --key YOUR_KEY --icao KLAX --date 25-03-2026 --time 14:00

Get your free API key: https://rapidapi.com/skylink-api-skylink-api-default/api/skylink-api
"""

import requests
import argparse


API_HOST = "skylink-api.p.rapidapi.com"

STATUS_SYMBOLS = {
    "Scheduled": "  ",
    "Boarding": ">",
    "Departed": "^",
    "En Route": "~",
    "Landed": "v",
    "Arrived": "OK",
    "Cancelled": "XX",
    "Diverted": "!>",
}


def get_headers(api_key: str) -> dict:
    return {
        "x-rapidapi-key": api_key,
        "x-rapidapi-host": API_HOST,
    }


def fetch_schedule(api_key: str, icao: str, schedule_type: str,
                   date: str = None, time: str = None) -> dict:
    params = {"icao": icao.upper()}
    if date:
        params["date"] = date
    if time:
        params["time"] = time

    endpoint = "departures" if schedule_type == "departures" else "arrivals"
    r = requests.get(
        f"https://{API_HOST}/v3/schedules/{endpoint}",
        headers=get_headers(api_key),
        params=params,
    )
    r.raise_for_status()
    return r.json()


def print_board(data: dict, schedule_type: str):
    icao = data["airport"]
    flights = data["flights"]

    title = "DEPARTURES" if schedule_type == "departures" else "ARRIVALS"
    print(f"\n{'=' * 80}")
    print(f"  {title} — {icao}  ({data.get('date', 'today')}) — {len(flights)} flights")
    print(f"{'=' * 80}")
    print(f"  {'Flight':<10} {'Airline':<22} {'Destination' if schedule_type == 'departures' else 'Origin':<20} {'Sched':<8} {'Est/Act':<8} {'Term':<5} {'Gate':<6} Status")
    print(f"  {'-' * 78}")

    for f in flights[:30]:
        status = f.get("status", "?")
        symbol = STATUS_SYMBOLS.get(status, "?")

        if schedule_type == "departures":
            dest = f.get("destination_city", f.get("destination_airport", "?"))
        else:
            dest = f.get("origin_city", f.get("origin_airport", "?"))

        sched = f.get("scheduled_time", "")[-8:-3] if f.get("scheduled_time") else "N/A"
        est = f.get("estimated_time", f.get("actual_time", ""))
        est_short = est[-8:-3] if est else "     "

        delay = f.get("delay_minutes", 0) or 0
        delay_str = f"+{delay}m" if delay > 0 else "     "

        print(
            f"  {f.get('flight_number', 'N/A'):<10} "
            f"{f.get('airline', {}).get('name', 'N/A')[:21]:<22} "
            f"{dest[:19]:<20} "
            f"{sched:<8} "
            f"{est_short:<8} "
            f"{str(f.get('terminal', '-')):<5} "
            f"{str(f.get('gate', '-')):<6} "
            f"{symbol} {status}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SkyLink Airport Schedule Board")
    parser.add_argument("--key", required=True, help="Your RapidAPI key")
    parser.add_argument("--icao", required=True, help="ICAO airport code (e.g. EGLL)")
    parser.add_argument("--type", choices=["departures", "arrivals"], default="departures",
                        help="Schedule type (default: departures)")
    parser.add_argument("--date", help="Date in DD-MM-YYYY format (default: today)")
    parser.add_argument("--time", help="Start time in HH:MM UTC (default: now)")
    args = parser.parse_args()

    data = fetch_schedule(args.key, args.icao, args.type, args.date, args.time)
    print_board(data, args.type)
