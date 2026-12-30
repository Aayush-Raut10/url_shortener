from pydantic import BaseModel, HttpUrl

class LinkCreate(BaseModel):
    original_url: HttpUrl


class LinkPatch(BaseModel):
    original_url: HttpUrl | None = None
    is_active: bool | None = None


class LinkOut(BaseModel):
    id: int
    short_code: str
    original_url: str
    is_active: bool
    clicks: int
    user_id: int  