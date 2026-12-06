from datetime import date

from pydantic import BaseModel, EmailStr


class PeriodItem(BaseModel):
    from_date: date
    to_date: date
    title: str


class ReviewModelSchema(BaseModel):
    name: str
    phone: str
    email: EmailStr
    educations: list[PeriodItem]
    jobs: list[PeriodItem]
