from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ....db.session import get_db
from ....db import models

router = APIRouter()

AVAILABLE_STYLES = [
    {
        "id": "neat",
        "name": "neat",
        "display_name": "Neat Student",
        "type": "font",
        "font_name": "Kalam",
        "description": "Clean, highly legible student lecture notes",
        "preview_path": None,
    },
    {
        "id": "casual",
        "name": "casual",
        "display_name": "Casual Natural",
        "type": "font",
        "font_name": "Caveat",
        "description": "Relaxed everyday notebook handwriting",
        "preview_path": None,
    },
    {
        "id": "cursive",
        "name": "cursive",
        "display_name": "Cursive Flow",
        "type": "font",
        "font_name": "Dancing Script",
        "description": "Elegant flowing cursive with connected letters",
        "preview_path": None,
    },
    {
        "id": "rounded",
        "name": "rounded",
        "display_name": "Rounded Friendly",
        "type": "font",
        "font_name": "Patrick Hand",
        "description": "Soft rounded curves and friendly letterforms",
        "preview_path": None,
    },
    {
        "id": "slanted",
        "name": "slanted",
        "display_name": "Slightly Slanted",
        "type": "font",
        "font_name": "Kalam",
        "description": "Rightward angled quick writing style",
        "preview_path": None,
    },
]


@router.get("/styles")
def list_handwriting_styles(db: Session = Depends(get_db)):
    """Return available handwriting styles for font and AI engines."""
    db_styles = db.query(models.HandwritingStyle).filter(models.HandwritingStyle.is_active == True).all()
    if db_styles:
        return [
            {
                "id": s.id,
                "name": s.name,
                "display_name": s.display_name,
                "type": s.type,
                "font_name": s.font_name,
                "preview_path": s.preview_path,
            }
            for s in db_styles
        ]
    return AVAILABLE_STYLES
