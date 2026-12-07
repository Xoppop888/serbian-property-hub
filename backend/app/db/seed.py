from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.enums import IntegrationMode
from app.db.models.locations import Location
from app.db.models.sources import Source
from app.db.session import SyncSessionLocal

SERBIAN_CITIES = [
    {
        "city_slug": "beograd",
        "city_name_sr": "Beograd",
        "city_name_ru": "Белград",
        "latitude": 44.8125,
        "longitude": 20.4612,
        "is_popular": True,
    },
    {
        "city_slug": "novi-sad",
        "city_name_sr": "Novi Sad",
        "city_name_ru": "Нови-Сад",
        "latitude": 45.2671,
        "longitude": 19.8335,
        "is_popular": True,
    },
    {
        "city_slug": "nis",
        "city_name_sr": "Niš",
        "city_name_ru": "Ниш",
        "latitude": 43.3209,
        "longitude": 21.8958,
        "is_popular": True,
    },
    {
        "city_slug": "subotica",
        "city_name_sr": "Subotica",
        "city_name_ru": "Суботица",
        "latitude": 46.1005,
        "longitude": 19.6651,
        "is_popular": True,
    },
    {
        "city_slug": "kragujevac",
        "city_name_sr": "Kragujevac",
        "city_name_ru": "Крагуевац",
        "latitude": 44.0128,
        "longitude": 20.9114,
        "is_popular": False,
    },
    {
        "city_slug": "pancevo",
        "city_name_sr": "Pančevo",
        "city_name_ru": "Панчево",
        "latitude": 44.8705,
        "longitude": 20.6403,
        "is_popular": True,
    },
    {
        "city_slug": "zrenjanin",
        "city_name_sr": "Zrenjanin",
        "city_name_ru": "Зренянин",
        "latitude": 45.3816,
        "longitude": 20.3861,
        "is_popular": False,
    },
    {
        "city_slug": "cacak",
        "city_name_sr": "Čačak",
        "city_name_ru": "Чачак",
        "latitude": 43.8914,
        "longitude": 20.3497,
        "is_popular": False,
    },
    {
        "city_slug": "kraljevo",
        "city_name_sr": "Kraljevo",
        "city_name_ru": "Кралево",
        "latitude": 43.7259,
        "longitude": 20.6896,
        "is_popular": False,
    },
    {
        "city_slug": "uzice",
        "city_name_sr": "Užice",
        "city_name_ru": "Ужице",
        "latitude": 43.8586,
        "longitude": 19.8488,
        "is_popular": False,
    },
    {
        "city_slug": "novi-pazar",
        "city_name_sr": "Novi Pazar",
        "city_name_ru": "Нови-Пазар",
        "latitude": 43.1367,
        "longitude": 20.5122,
        "is_popular": False,
    },
]

DEFAULT_SOURCES = [
    {
        "code": "4zida",
        "name": "4zida.rs",
        "base_url": "https://www.4zida.rs",
        "integration_mode": IntegrationMode.DISABLED,
        "is_enabled": False,
    },
    {
        "code": "nekretnine",
        "name": "Nekretnine.rs",
        "base_url": "https://www.nekretnine.rs",
        "integration_mode": IntegrationMode.DISABLED,
        "is_enabled": False,
    },
    {
        "code": "halooglasi",
        "name": "Halo Oglasi Nekretnine",
        "base_url": "https://www.halooglasi.com/nekretnine",
        "integration_mode": IntegrationMode.DISABLED,
        "is_enabled": False,
    },
    {
        "code": "cityexpert",
        "name": "City Expert",
        "base_url": "https://cityexpert.rs",
        "integration_mode": IntegrationMode.DISABLED,
        "is_enabled": False,
    },
    {
        "code": "sasomange",
        "name": "Sasomange.rs",
        "base_url": "https://sasomange.rs",
        "integration_mode": IntegrationMode.DISABLED,
        "is_enabled": False,
    },
]


def seed_initial_data(session: Session) -> None:
    for city in SERBIAN_CITIES:
        exists = session.execute(
            select(Location).where(
                Location.city_slug == city["city_slug"],
                Location.district_slug.is_(None),
            )
        ).scalar_one_or_none()
        if not exists:
            session.add(Location(**city))

    for src in DEFAULT_SOURCES:
        existing_source = session.execute(
            select(Source).where(Source.code == src["code"])
        ).scalar_one_or_none()
        if not existing_source:
            session.add(Source(**src))

    session.commit()


if __name__ == "__main__":
    with SyncSessionLocal() as db:
        seed_initial_data(db)
