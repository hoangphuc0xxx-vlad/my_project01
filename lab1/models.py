from sqlalchemy import Column, Integer, String, Numeric, Text, CheckConstraint, DateTime
try:
    from .database import Base
except ImportError:
    from database import Base

class Product(Base):
    __tablename__ = 'Products'
    __table_args__ = (CheckConstraint('price >= 0'), CheckConstraint('quantity >= 0'))
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    price = Column(Numeric(18, 2), nullable=False)
    quantity = Column(Integer, nullable=False)
    description = Column(Text, nullable=False, default='')
    # NULL: còn sử dụng; có thời gian: đã xóa mềm.
    deleted_at = Column(DateTime(timezone=True), nullable=True)
