# Import all the models here so Alembic can discover them
from app.db.session import Base
from app.models.attorney import Attorney
from app.models.lead import Lead
from app.models.email_notification import EmailNotification
