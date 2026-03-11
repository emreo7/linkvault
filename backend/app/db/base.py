# Import all models here so Alembic can discover them
from app.db.session import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.link import Link  # noqa: F401
from app.models.click_event import ClickEvent  # noqa: F401
