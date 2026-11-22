from pydantic import BaseModel
from typing import Optional


class StyleOut(BaseModel):
    id: str
    name: str
    display_name: str
    type: str
    font_name: Optional[str] = None
    preview_path: Optional[str] = None

    class Config:
        from_attributes = True
