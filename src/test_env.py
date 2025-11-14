import os
from dotenv import load_dotenv

print("Loading .env ...")
load_dotenv()

print("META_TOKEN =", os.getenv("META_TOKEN"))
