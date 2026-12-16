from sqlalchemy import text,create_engine
from app.database import settings 

test_engine = create_engine(settings.DATABASE_URL)

with test_engine.connect() as connection:

    result = connection.execute(text("SELECT 1"))

    print("¡Conexión con PostgreSQL correcta!")

    print("Resultado de la consulta:", result.scalar())

test_engine.dispose()