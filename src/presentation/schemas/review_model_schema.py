from datetime import date, datetime
from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, EmailStr


def parse_date_or_now(value: Any) -> Any:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str):
        token = value.strip().upper()
        if token in {"NOW", "TODAY", "PRESENTE", "ACTUAL", "ACTUALIDAD"}:
            return date.today()
        return date.fromisoformat(value.strip())
    return value

FlexibleDate = Annotated[date, BeforeValidator(parse_date_or_now)]

class PeriodItem(BaseModel):
    from_date: FlexibleDate | None
    to_date: FlexibleDate | None
    title: str
    currently: bool = False

class University(BaseModel):
    name: str

class Education(PeriodItem):
    university: University

class ReviewModelSchema(BaseModel):
    name: str
    phone: str | None
    email: EmailStr | None
    current_location: str | None
    educations: list[Education]
    jobs: list[PeriodItem]
    keywords: list[str]
