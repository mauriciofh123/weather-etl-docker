# Weather ETL Pipeline (Python + PostgreSQL + Docker)

Pipeline de ingesta de datos contenerizado que extrae información meteorológica en tiempo real desde la API pública de [Open-Meteo](https://open-meteo.com/) y la carga de forma idempotente en PostgreSQL.

## Arquitectura y Flujo
1. **Extract:** Script en Python (`requests`) consulta el clima actual para Lima, Perú.
2. **Load:** Inserta los registros en la tabla `weather_raw` en PostgreSQL (`psycopg2`).
3. **Idempotencia:** Utiliza restricción `UNIQUE` sobre `observed_at` y cláusula `ON CONFLICT DO NOTHING` para evitar registros duplicados en ejecuciones repetidas.
4. **Contenerización:** Empaquetado con Docker y orquestado localmente con Docker Compose.

## Estructura del Proyecto
```text
.
├── app/
│   ├── Dockerfile
│   ├── ingest.py
│   └── requirements.txt
├── .env.example
├── .gitignore
└── docker-compose.yml
