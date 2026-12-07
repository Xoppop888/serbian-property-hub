from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.db.enums import IntegrationMode


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    base_url: str
    integration_mode: IntegrationMode
    is_enabled: bool
    rate_limit_rpm: int
    robots_checked_at: datetime | None = None
    tos_checked_at: datetime | None = None
