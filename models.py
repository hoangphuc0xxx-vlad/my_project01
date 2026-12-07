from sqlalchemy import column, Integer, String, DateTime
from database import base
from datetime import datetime

class abc(base):
    __tablename__ = "abc"

    id = column(Integer, primary_key=True, index=True)
    title = column(String, nullable=False)
    content = column(String, nullable=False)
    created_at = column(DateTime, default=datetime.now)

    