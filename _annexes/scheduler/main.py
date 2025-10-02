# Description: Main file to run the scheduler
from scheduler_cron import traduire_cron_en_francais, execute_cron
import crontab
from dotenv import load_dotenv

load_dotenv()


if __name__ == "__main__":
    execute_cron()
    traduire_cron_en_francais()