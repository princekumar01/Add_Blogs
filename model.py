from sqlalchemy import Column, Integer, String, func, DateTime
from database import Base

class Blog(Base):
    __tablename__ = 'blogs'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    body = Column(String)
    date_created = Column(DateTime(timezone=True),server_default=func.current_timestamp())
