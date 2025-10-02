import os
from dotenv import load_dotenv

load_dotenv()
# --- Configuration ---
cron_schedule = os.getenv('CRON_SCHEDULE')
python_path = os.getenv('PYTHON_PATH')
script_path = os.getenv('SCRIPT_PATH')
# --- Fin Configuration ---