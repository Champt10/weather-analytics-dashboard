# Weather Analytics Dashboard

An interactive weather analytics dashboard built with Python, Streamlit, SQLite, and the Open-Meteo API.

This project allows users to search for weather data, analyze historical temperature trends, compare cities, visualize data with interactive graphs, and export datasets as CSV files.

---

# Features

## Weather Search
- Search current weather conditions
- View 7-day forecasts
- Interactive forecast charts
- Automatic weather data storage

## Weather Statistics
- Average temperature analytics
- Highest and lowest recorded temperatures
- Rolling average temperature trends
- Historical temperature visualization
- CSV export support

## Compare Cities
- Compare temperature trends between multiple cities
- Interactive Plotly graphs
- Automatic historical weather backfilling
- CSV export support

## Weather Database
- Browse stored weather data
- Filter by city
- Sort records
- Export database records as CSV

## Automatic Historical Backfill
If a city does not already contain enough historical data, the application automatically downloads approximately one year of weather history using the Open-Meteo Archive API.

---

# Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- Plotly
- Matplotlib
- Open-Meteo API

---

# Installation

## Clone the Repository

```bash
git clone <your-repository-url>
```

## Navigate Into the Project Directory

```bash
cd weather-dashboard
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
streamlit run app.py
```

---

# Project Structure

```text
weather-dashboard/
│
├── app.py
├── database.py
├── weather_api.py
├── weather.db
├── requirements.txt
├── README.md
```

---

# Dashboard Pages

## Weather Search
Search for current weather conditions and view 7-day forecast data.

## Weather Statistics
Analyze historical weather data using statistics and rolling average graphs.

## Compare Cities
Compare historical temperature trends between multiple cities using interactive line charts.

## Weather Database
View, filter, sort, and export stored weather data.

---

# Data Sources

Weather data is provided by the Open-Meteo API:

- Forecast API
- Geocoding API
- Historical Archive API

---

# Screenshots

## Dashboard

![Dashboard](screenshots/dashboard.png)

---

## Weather Forecast

![Forecast](screenshots/forecast.png)

---

## Weather Statistics

![Statistics](screenshots/statistics.png)

---

## City Comparison

![Comparison](screenshots/comparison.png)

---

## Weather Database

![Database](screenshots/database.png)
