from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from bd.connect_db import Base
import datetime

advertisement_images = Table(
    'advertisement_images',
    Base.metadata,
    Column('advertisement_id', Integer, ForeignKey('advertisements.id')),
    Column('image_id', Integer, ForeignKey('images.id'))
)

class Advertisement(Base):
    __tablename__ = "advertisements" 
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    connection = Column(String(15), nullable=False)
    price = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # связи
    user = relationship("User", back_populates="advertisements")
    images = relationship("Image", secondary=advertisement_images, back_populates="advertisements")  # Исправлено на "Image"
    
class Image(Base):
    __tablename__ = "images"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    advertisements = relationship("Advertisement", secondary=advertisement_images, back_populates="images")