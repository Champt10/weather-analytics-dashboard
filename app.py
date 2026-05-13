import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

from datetime import datetime

from weather_api import (
    get_weather,
    get_historical_weather
)

from database import (
    create_table,
    insert_weather,
    insert_forecast,
    view_records,
    get_weather_stats,
    compare_cities,
    city_exists
)


create_table()


def format_datetime(date_string):

    try:

        dt = datetime.fromisoformat(date_string)

        return dt.strftime("%B %d, %Y - %I:%M %p")

    except:

        return date_string


def ensure_city_data(city):

    if city_exists(city):
        return

    historical = get_historical_weather(city)

    if not historical:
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


st.set_page_config(
    page_title="Weather Analytics Dashboard",
    layout="wide"
)

st.title("Weather Analytics Dashboard")

records = view_records()

total_records = len(records)

unique_cities = len(
    set(record[0] for record in records)
)

col1, col2 = st.columns(2)

col1.metric(
    "Total Weather Records",
    total_records
)

col2.metric(
    "Tracked Cities",
    unique_cities
)

st.divider()

page = st.sidebar.selectbox(
    "Choose a Feature",
    [
        "Weather Search",
        "Weather Statistics",
        "Compare Cities",
        "Weather Database"
    ]
)


# WEATHER SEARCH

if page == "Weather Search":

    st.header("Weather Search")

    city = st.text_input("Enter a city")

    if st.button("Get Weather"):

        weather = get_weather(city)

        if not weather:

            st.error("City not found.")

        else:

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

            tab1, tab2 = st.tabs([
                "Current Weather",
                "7 Day Forecast"
            ])

            with tab1:

                st.subheader(
                    f"Current Weather - {weather['city']}"
                )

                st.write(
                    f"Temperature: {weather['temperature']}°F"
                )

                st.write(
                    f"Humidity: {weather['humidity']}%"
                )

                st.write(
                    f"Wind Speed: {weather['wind_speed']} mph"
                )

                st.write(
                    f"Time: {format_datetime(weather['recorded_at'])}"
                )

            with tab2:

                forecast_df = pd.DataFrame(
                    weather["forecast"]
                )

                st.dataframe(forecast_df)

                forecast_chart_df = pd.DataFrame({
                    "Date": list(forecast_df["date"]) * 2,
                    "Temperature": (
                        list(forecast_df["max_temp"]) +
                        list(forecast_df["min_temp"])
                    ),
                    "Type": (
                        ["High Temp"] * len(forecast_df) +
                        ["Low Temp"] * len(forecast_df)
                    )
                })

                fig = px.line(
                    forecast_chart_df,
                    x="Date",
                    y="Temperature",
                    color="Type",
                    markers=True,
                    title=f"7 Day Forecast - {weather['city']}"
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )


# WEATHER STATISTICS

elif page == "Weather Statistics":

    st.header("Weather Statistics")

    city = st.text_input(
        "Enter a city for statistics"
    )

    if st.button("Show Statistics"):

        ensure_city_data(city)

        records = view_records()

        city_records = []

        for record in records:

            record_city, temp, humidity, wind, time = record

            if record_city.lower() == city.lower():

                parsed_time = pd.to_datetime(time)

                city_records.append({
                    "Temperature": temp,
                    "Time": parsed_time
                })

        if not city_records:

            st.error("No data found.")

        else:

            df = pd.DataFrame(city_records)

            df = df.sort_values("Time")

            df["Rolling Average"] = (
                df["Temperature"]
                .rolling(7)
                .mean()
            )

            avg_temp = df["Temperature"].mean()
            max_temp = df["Temperature"].max()
            min_temp = df["Temperature"].min()

            hottest_day = df.loc[
                df["Temperature"].idxmax()
            ]

            coldest_day = df.loc[
                df["Temperature"].idxmin()
            ]

            st.subheader(city.title())

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Average Temp",
                f"{avg_temp:.2f}°F"
            )

            col2.metric(
                "Highest Temp",
                f"{max_temp:.2f}°F"
            )

            col3.metric(
                "Lowest Temp",
                f"{min_temp:.2f}°F"
            )

            st.write(
                f"Total Records: {len(df)}"
            )

            st.write(
                f"Hottest Day: {hottest_day['Time'].strftime('%B %d, %Y')}"
            )

            st.write(
                f"Coldest Day: {coldest_day['Time'].strftime('%B %d, %Y')}"
            )

            fig = px.line(
                df,
                x="Time",
                y=[
                    "Temperature",
                    "Rolling Average"
                ],
                title=f"{city.title()} Temperature History"
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            csv = df.to_csv(index=False)

            st.download_button(
                "Download Statistics CSV",
                csv,
                f"{city}_statistics.csv",
                "text/csv"
            )


# COMPARE CITIES

elif page == "Compare Cities":

    st.header("Compare Cities")

    city_input = st.text_input(
        "Enter cities separated by commas"
    )

    if st.button("Compare"):

        cities = city_input.split(",")

        for city in cities:

            ensure_city_data(city.strip())

        records = view_records()

        comparison_data = []

        for city in cities:

            city = city.strip()

            for record in records:

                record_city, temp, humidity, wind, time = record

                if record_city.lower() == city.lower():

                    comparison_data.append({
                        "City": city.title(),
                        "Temperature": temp,
                        "Date": pd.to_datetime(time)
                    })

        df = pd.DataFrame(comparison_data)

        df = df.sort_values("Date")

        fig = px.line(
            df,
            x="Date",
            y="Temperature",
            color="City",
            title="City Temperature Comparison"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        csv = df.to_csv(index=False)

        st.download_button(
            "Download Comparison CSV",
            csv,
            "city_comparison.csv",
            "text/csv"
        )


# WEATHER DATABASE

elif page == "Weather Database":

    st.header("Weather Database")

    records = view_records()

    if not records:

        st.warning(
            "No weather records found."
        )

    else:

        formatted_records = []

        for city, temp, humidity, wind, time in records:

            formatted_records.append({
                "City": city,
                "Temperature": temp,
                "Humidity": humidity,
                "Wind Speed": wind,
                "Time": format_datetime(time)
            })

        df = pd.DataFrame(formatted_records)

        cities = ["All"] + sorted(
            df["City"].unique().tolist()
        )

        selected_city = st.selectbox(
            "Filter by City",
            cities
        )

        if selected_city != "All":

            df = df[df["City"] == selected_city]

        sort_option = st.selectbox(
            "Sort By",
            ["Newest First", "Oldest First"]
        )

        if sort_option == "Newest First":

            df = df.iloc[::-1]

        st.dataframe(df)

        st.write(
            f"Total Records: {len(df)}"
        )

        csv = df.to_csv(index=False)

        st.download_button(
            "Download Database CSV",
            csv,
            "weather_database.csv",
            "text/csv"
        )