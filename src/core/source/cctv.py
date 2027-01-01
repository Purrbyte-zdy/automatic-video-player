from datetime import datetime, timedelta

CCTV_NEWS_URL = "https://tv.cctv.com/lm/xw30f/"


def news_date(now: datetime | None = None) -> str:
    current = now or datetime.now()
    if current.hour < 13:
        current -= timedelta(days=1)
    return current.strftime("%Y%m%d")
