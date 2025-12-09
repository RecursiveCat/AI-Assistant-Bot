from dotenv import load_dotenv
import os

from loguru import logger
import sys


logger.remove()
logger.add(sys.stdout, level="INFO", format="<green>{time}</green> | <level>{level}</level> | <cyan>{message}</cyan>")
logger.add(
    "logs.log",
    level="DEBUG",
    rotation="1 MB",
    compression="zip",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    backtrace=True,
    diagnose=True,
)


load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

AI_MODEL = os.getenv("AI_MODEL")
AI_EMBEDDINGS_MODEL = os.getenv("AI_EMBEDDINGS_MODEL")
OPENAI_TOKEN = os.getenv("OPENAI_TOKEN")


# POSTGRES_USER = os.getenv("POSTGRES_USER")
# POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
# POSTGRES_DB = os.getenv("POSTGRES_DB")
# POSTGRES_HOST = os.getenv("POSTGRES_HOST")
# POSTGRES_PORT = os.getenv("POSTGRES_PORT")