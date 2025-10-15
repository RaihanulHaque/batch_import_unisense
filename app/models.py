from sqlalchemy import Column, String, Boolean, Integer, BigInteger, Text, TIMESTAMP, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    username = Column(String, unique=True, nullable=False)
    first_name = Column(String)
    last_name = Column(String)
    profile_image_url = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)
    organization_name = Column(String, nullable=True)
    role = Column(String, default="admin")
    is_active = Column(Boolean, default=True)
    email_verified = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    last_login_at = Column(TIMESTAMP, nullable=True)
    user_metadata = Column(JSON, nullable=True)
    # relations
    customers = relationship("Customer", back_populates="user", cascade="all, delete-orphan")
    batch_operations = relationship("BatchOperation", back_populates="user", cascade="all, delete-orphan")

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(String, primary_key=True, index=True)
    first_name = Column(String)
    last_name = Column(String)
    email = Column(String, unique=True, nullable=False, index=True)
    phone = Column(String, nullable=True)
    source = Column(JSON, nullable=True)
    address_line = Column(JSON, nullable=True)
    city = Column(String, nullable=True)
    state = Column(String, nullable=True)
    country = Column(String, nullable=True)
    postal_code = Column(String, nullable=True)
    customer_metadata = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)
    total_conversations = Column(Integer, default=0)
    first_contact_at = Column(TIMESTAMP, nullable=True)
    last_contact_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    user = relationship("User", back_populates="customers")

class BatchOperation(Base):
    __tablename__ = "batch_operations"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    user = relationship("User", back_populates="batch_operations")
    operation_type = Column(String, default="customer_upload")
    entity_type = Column(String, default="customer")
    file_name = Column(String, nullable=False)
    file_url = Column(String, nullable=True)
    file_size = Column(BigInteger, nullable=True)
    status = Column(String, default="pending")  # pending, processing, completed, failed
    total_records = Column(Integer, default=0)
    processed_records = Column(Integer, default=0)
    successful_records = Column(Integer, default=0)
    failed_records = Column(Integer, default=0)
    error_details = Column(JSON, nullable=True)
    result_data = Column(JSON, nullable=True)
    started_at = Column(TIMESTAMP, nullable=True)
    completed_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())