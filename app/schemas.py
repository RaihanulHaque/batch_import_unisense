from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, Dict, Any, List

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    first_name: str
    last_name: str
    organization_name: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    first_name: str
    last_name: str
    organization_name: Optional[str] = None
    is_active: bool
    
    class Config:
        from_attributes = True

class CustomerBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    source: Optional[List[str]] = None
    address_line: Optional[List[str]] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    customer_metadata: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None

class UploadJobResponse(BaseModel):
    batch_id: str
    status: str
    message: str
    
class BatchStatusResponse(BaseModel):
    id: str
    user_id: str
    operation_type: str
    entity_type: str
    file_name: str
    file_size: Optional[int] = None
    status: str
    total_records: int
    processed_records: int
    successful_records: int
    failed_records: int
    error_details: Optional[Dict[str, Any]] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True