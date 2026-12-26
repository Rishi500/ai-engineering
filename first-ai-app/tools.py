from datetime import datetime


def get_date_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

