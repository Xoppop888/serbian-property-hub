from pydantic import BaseModel, ConfigDict


class LocationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    city_slug: str
    city_name_sr: str
    city_name_ru: str
    district_slug: str | None = None
    district_name_sr: str | None = None
    district_name_ru: str | None = None
    parent_id: int | None = None
    latitude: float | None = None
    longitude: float | None = None
    is_popular: bool
    is_active: bool


class LocationCreate(BaseModel):
    city_slug: str
    city_name_sr: str
    city_name_ru: str
    district_slug: str | None = None
    district_name_sr: str | None = None
    district_name_ru: str | None = None
    parent_id: int | None = None
    latitude: float | None = None
    longitude: float | None = None
    is_popular: bool = False
