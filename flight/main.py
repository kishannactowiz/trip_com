from DrissionPage import Chromium
import json
from parsar import parse_trip_flights
from DrissionPage.common import Keys
browser = Chromium()
tab= browser.latest_tab


tab.get("https://in.trip.com/")
tab.wait(1)
flight_tab = tab.ele('xpath://span[text()="Flights"]')
flight_tab.click()
print(tab.url)
print(tab.title)

tab.wait(8)

inputs = tab.eles('tag:input')
print("Total inputs:", len(inputs))

tab.wait(3)
from_input = tab.ele('xpath://input[@data-testid="search_city_from0"]')
from_input.click()
from_input.clear()
from_input.input("Delhi")
tab.wait(2)

# click "New Delhi · All airports"
delhi_option = tab.ele( 'xpath://li//div[@role="button"][.//b[contains(text(),"Delhi")]]')
delhi_option.click()
tab.wait(1)
to_input = tab.ele('xpath://input[@data-testid="search_city_to0"]')
to_input.click()
to_input.clear()
to_input.input("Mumbai")
tab.wait(2)
mumbai_option = tab.ele('xpath://li//div[@role="button"][.//b[contains(text(),"Mumbai")]]')
mumbai_option.click()

# click departure input
depart_input = tab.ele('xpath://input[@data-testid="search_date_depart0"]')
depart_input.click()
tab.wait(1)

# select departure date
depart_date = tab.ele(
    'xpath://div[contains(@aria-label,"Friday, July 10, 2026")]'
)
depart_date.click()
tab.wait(1)

# select return date
return_date = tab.ele(
    'xpath://div[contains(@aria-label,"Wednesday, July 15, 2026")]'
)
return_date.click()
tab.wait(1)
#
# elements = tab.eles('xpath://*[@aria-label]')
#
# print("Total:", len(elements))
# for e in elements:
#     print(e.tag, e.attr("aria-label"))

API_KEY = "FlightListSearchSSE"

tab.listen.start(API_KEY)
# search
search_btn = tab.ele('xpath://div[@data-testid="search_btn"]')
search_btn.click()

# wait for API
packet = tab.listen.wait(timeout=30)

response_body = packet.response.body

flights = parse_trip_flights(response_body)

with open("trip_flights_output.json", "w", encoding="utf-8") as f:
    json.dump(flights, f, indent=4, ensure_ascii=False)

print("Total records:", len(flights))
print(json.dumps(flights[:2], indent=4, ensure_ascii=False))
