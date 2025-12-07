from config import settings

# Convert postgresql:// to postgres:// for Tortoise ORM compatibility
db_url = settings.DATABASE_URL.replace("postgresql://", "postgres://", 1)

TORTOISE_ORM = {
    "connections": {
        "default": db_url
    },
    "apps": {
        "models": {
            "models": ["models", "aerich.models"],
            "default_connection": "default",
        }
    }
} 