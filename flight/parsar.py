
import json
from datetime import datetime

AIRLINE_MAP = {
    "6E": "IndiGo",
    "AI": "Air India",
    "IX": "Air India Express",
    "QP": "Akasa Air",
    "UK": "Vistara",
    "SG": "SpiceJet",
}

def safe_terminal(value):
    return f"Terminal - {value}" if value else ''

def minutes_to_duration(minutes):
    h = minutes // 60
    m = minutes % 60
    return f"{h}:{m:02d}:00"

def parse_datetime(dt):
    obj = datetime.strptime(dt, "%Y-%m-%d %H:%M:%S")
    return obj.strftime("%d-%m-%Y"), obj.strftime("%H:%M")

def extract_json_from_sse(response_body):
    """
    Trip.com response comes like:
    data:{json}
    """
    if isinstance(response_body, dict):
        return response_body

    text = str(response_body).strip()

    json_objects = []

    for line in text.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            json_text = line.replace("data:", "", 1).strip()
            if json_text:
                try:
                    json_objects.append(json.loads(json_text))
                except json.JSONDecodeError:
                    pass

    if json_objects:
        return json_objects[-1]

    return json.loads(text)

def parse_trip_flights(response_body):
    data = extract_json_from_sse(response_body)

    currency = (
        data.get("basicInfo", {}).get("currency")
        or data.get("head", {}).get("currency")
        or ""
    )

    final_output = []

    itinerary_list = data.get("itineraryList", [])

    for itinerary in itinerary_list:
        flight_rows = []

        journey_list = itinerary.get("journeyList", [])

        for journey in journey_list:
            for seg in journey.get("transSectionList", []):
                if seg.get("transportType") != "FLIGHT":
                    continue

                depart_date, depart_time = parse_datetime(seg.get("departDateTime"))
                _, arrive_time = parse_datetime(seg.get("arriveDateTime"))

                depart_point = seg.get("departPoint", {})
                arrive_point = seg.get("arrivePoint", {})
                flight_info = seg.get("flightInfo", {})

                airline_code = (
                    flight_info.get("actualAirlineCode")
                    or flight_info.get("airlineCode")
                    or ""
                )

                flight_rows.append({
                    "source": depart_point.get("cityName", ""),
                    "destination": arrive_point.get("cityName", ""),
                    "date": depart_date,
                    "departure": depart_time,
                    "arrival": arrive_time,
                    "departure_terminal": safe_terminal(depart_point.get("terminal")),
                    "arrival_terminal": safe_terminal(arrive_point.get("terminal")),
                    "durationtime": minutes_to_duration(seg.get("duration", 0)),
                    "airline": AIRLINE_MAP.get(airline_code, airline_code),
                    "cl": "ECONOMY",
                    "flight_no": flight_info.get("flightNo", "")
                })

        policies = itinerary.get("policies", [])

        if not policies:
            final_output.append({
                "data": flight_rows,
                "price_currency": currency,
                "base_price": None,
                "tax_price": None,
                "final_price": None
            })
            continue

        for policy in policies:
            price = policy.get("price", {})
            adult = price.get("adult", {})

            final_output.append({
                "data": flight_rows,
                "price_currency": currency,
                "base_price": float(adult.get("salePrice", 0)),
                "tax_price": float(adult.get("tax", 0)),
                "final_price": float(adult.get("totalPrice", price.get("totalPrice", 0)))
            })

    return final_output