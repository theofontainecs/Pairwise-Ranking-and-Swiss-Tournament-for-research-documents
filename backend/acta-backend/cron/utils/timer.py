# verify is script should run or not depending on the hour of the day (used for llm)
from datetime import datetime, time

from settings import get_settings


def verify_can_run():
    current = datetime.now()
    if ((  # if we are the day before
            current.time() > time(get_settings().target_hour + 2, get_settings().target_minute)
    ) or (  # if we are the right day
            current.time() < time(get_settings().target_hour, get_settings().target_minute)
    )):
        return

    print("Must stop because of the time.")
    exit(0)
