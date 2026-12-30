import os
import logging
import requests
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

API_URL = "https://api.open-meteo.com/v1/forecast?latitude=-12.0464&longitude=-77.0428&current_weather=true"

def extract_weather():
    logging.info("Consultando API de Open-Meteo...")
    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()
    data = response.json()["current_weather"]
    return {
        "time": data["time"],
        "temperature": data["temperature"],
        "windspeed": data["windspeed"],
        "winddirection": data["winddirection"],
    }

def load_to_postgres(record):
    conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST"),
        port=os.getenv("POSTGRES_PORT"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS weather_raw (
                    id SERIAL PRIMARY KEY,
                    observed_at TIMESTAMP NOT NULL UNIQUE,
                    temperature FLOAT,
                    windspeed FLOAT,
                    winddirection FLOAT,
                    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                INSERT INTO weather_raw (observed_at, temperature, windspeed, winddirection)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (observed_at) DO NOTHING;
            """, (record["time"], record["temperature"], record["windspeed"], record["winddirection"]))
            
            inserted = cur.rowcount > 0
        conn.commit()
        
        if inserted:
            logging.info(f"Nuevo registro insertado: {record}")
        else:
            logging.info(f"Registro ya existente para {record['time']}. Omitido (idempotencia).")
    finally:
        conn.close()

if __name__ == "__main__":
    weather_data = extract_weather()
    load_to_postgres(weather_data)