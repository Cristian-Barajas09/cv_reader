from typing import Literal
from uuid import UUID

from pydantic import BaseModel


class CvCheckResponse(BaseModel):
    """CV CheckResponse"""

    status: Literal["ok", "failed"]
    channel_id: UUID
