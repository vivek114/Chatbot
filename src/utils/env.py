import os
from dotenv import load_dotenv

def load_env():
    load_dotenv()
    # default DRY_RUN true
    if "DRY_RUN" not in os.environ:
        os.environ["DRY_RUN"] = "true"
