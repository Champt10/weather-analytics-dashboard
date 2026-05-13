import matplotlib.pyplot as plt

from datetime import datetime

from database import (
    create_table,
    insert_weather,
    insert_forecast,
    view_records,
    get_weather_stats,
    compare_cities,
    city_exists
)

from weather_api import (
    get_weather,
    get_historical_weather
)


def format_datetime(date_string):

    try:

        dt = datetime.fromisoformat(date_string)

        return dt.strftime("%B %d, %Y - %I:%M %p")

    except:

        return date_string


def ensure_city_data(city):

    if city_exists(city):
        return

    print(f"\nNo existing data for {city}.")
    print("Backfilling historical weather data...")

    historical = get_historical_weather(city)

    if not historical:
        print("Could not backfill city.")
        return

    for day in historical["history"]:

        avg_temp = (day["high"] + day["low"]) / 2

        insert_weather(
            historical["city"],
            avg_temp,
            0,
            0,
            day["date"]
        )

    print(f"Finished backfilling {historical['city']}.")


def show_graph(weather):

    dates = []
    max_temps = []
    min_temps = []

    for day in weather["forecast"]:
        dates.append(day["date"])
        max_temps.append(day["max_temp"])
        min_temps.append(day["min_temp"])

    plt.figure(figsize=(10, 5))

    plt.plot(dates, max_temps, marker="o", label="High Temp")
    plt.plot(dates, min_temps, marker="o", label="Low Temp")

    plt.title(f"7 Day Forecast - {weather['city']}")
    plt.xlabel("Date")
    plt.ylabel("Temperature (°F)")

    plt.xticks(rotation=45)

    plt.legend()

    plt.tight_layout()

    plt.show()


def show_stats():

    city = input("\nEnter city for statistics: ").strip()

    ensure_city_data(city)

    stats = get_weather_stats(city)

    if not stats or stats[0] is None:
        print("No data found.")
        return

    avg_temp, max_temp, min_temp = stats

    print(f"""
City: {city.title()}

Average Temperature: {avg_temp:.2f}°F
Highest Recorded Temperature: {max_temp}°F
Lowest Recorded Temperature: {min_temp}°F
""")


def compare_city_weather():

    city_input = input("""
Enter cities separated by commas:

Example:
Charlotte, New York, Chicago

> """)

    cities = city_input.split(",")

    for city in cities:

        ensure_city_data(city.strip())

    plt.figure(figsize=(12, 6))

    print("\n--- City Temperature Comparison ---")

    for city in cities:

        city = city.strip()

        records = view_records()

        city_records = []

        for record in records:

            record_city, temp, humidity, wind, time = record

            if record_city.lower() == city.lower():

                city_records.append((time, temp))

        city_records.sort()

        dates = []
        temps = []

        for time, temp in city_records:

            date_obj = datetime.fromisoformat(time)

            dates.append(date_obj)
            temps.append(temp)

        if temps:

            avg_temp = sum(temps) / len(temps)

            print(f"""
City: {city.title()}
Average Temperature: {avg_temp:.2f}°F
Records Found: {len(temps)}
""")

            plt.plot(dates, temps, label=city.title())

    plt.title("City Temperature Comparison")
    plt.xlabel("Date")
    plt.ylabel("Temperature (°F)")

    plt.legend()

    plt.gcf().autofmt_xdate()

    plt.tight_layout()

    plt.show()


def backfill_weather():

    city = input("\nEnter city to backfill: ").strip()

    historical = get_historical_weather(city)

    if not historical:
        print("City not found.")
        return

    for day in historical["history"]:

        avg_temp = (day["high"] + day["low"]) / 2

        insert_weather(
            historical["city"],
            avg_temp,
            0,
            0,
            day["date"]
        )

    print(f"""
Inserted {len(historical['history'])} days of historical weather
for {historical['city']}.
""")


def save_weather():

    city = input("\nEnter a city: ").strip()

    weather = get_weather(city)

    if not weather:
        print("City not found.")
        return

    print(f"\nFound city: {weather['city']}")

    insert_weather(
        weather["city"],
        weather["temperature"],
        weather["humidity"],
        weather["wind_speed"],
        weather["recorded_at"]
    )

    for day in weather["forecast"]:

        insert_forecast(
            weather["city"],
            day["date"],
            day["max_temp"],
            day["min_temp"]
        )

    while True:

        print("""
What would you like to view?

1. Current Weather
2. 7 Day Forecast
3. Forecast Graph
4. All
5. Back
""")

        choice = input("Choose an option: ").strip()

        if choice == "1":

            print(f"""
City: {weather['city']}
Temperature: {weather['temperature']}°F
Humidity: {weather['humidity']}%
Wind Speed: {weather['wind_speed']} mph
Time: {format_datetime(weather['recorded_at'])}
""")

        elif choice == "2":

            print("\n--- 7 Day Forecast ---")

            for day in weather["forecast"]:

                print(f"""
City: {weather['city']}
High: {day['max_temp']}°F
Low: {day['min_temp']}°F
Date: {format_datetime(day['date'])}
""")

        elif choice == "3":

            show_graph(weather)

        elif choice == "4":

            print(f"""
City: {weather['city']}
Temperature: {weather['temperature']}°F
Humidity: {weather['humidity']}%
Wind Speed: {weather['wind_speed']} mph
Time: {format_datetime(weather['recorded_at'])}
""")

            print("\n--- 7 Day Forecast ---")

            for day in weather["forecast"]:

                print(f"""
City: {weather['city']}
High: {day['max_temp']}°F
Low: {day['min_temp']}°F
Date: {format_datetime(day['date'])}
""")

            show_graph(weather)

        elif choice == "5":

            break

        else:

            print("Invalid option.")


def show_records():

    records = view_records()

    if not records:
        print("\nNo weather records found.")
        return

    print("\n--- Weather History ---")

    for city, temp, humidity, wind, time in records:

        print(f"""
City: {city}
Temperature: {temp}°F
Humidity: {humidity}%
Wind Speed: {wind} mph
Time: {format_datetime(time)}
-------------------------
""")


def main():

    create_table()

    while True:

        print("""
--- Weather Tracker ---

1. Search Weather
2. View Weather History
3. Weather Statistics
4. Backfill Historical Data
5. Compare Cities
6. Exit
""")

        choice = input("Choose an option: ").strip()

        if choice == "1":

            save_weather()

        elif choice == "2":

            show_records()

        elif choice == "3":

            show_stats()

        elif choice == "4":

            backfill_weather()

        elif choice == "5":

            compare_city_weather()

        elif choice == "6":

            print("Goodbye!")
            break

        else:

            print("Invalid option.")


if __name__ == "__main__":
    main()