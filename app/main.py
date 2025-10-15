from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import get_db, init_db
from app.models import BatchOperation
from app.schemas import UploadJobResponse, BatchStatusResponse
from app.tasks import process_customer_upload
import uuid
import os
from pathlib import Path

app = FastAPI(title="Customer Batch Upload API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.on_event("startup")
async def startup_event():
    init_db()

@app.get("/")
async def root():
    return {"message": "Customer Batch Upload API", "status": "running"}

@app.post("/upload", response_model=UploadJobResponse)
async def upload_customers(
    file: UploadFile = File(...),
    user_id: str = "default-user",  # TODO: Get from auth token
    db: Session = Depends(get_db)
):
    # Validate file type
    if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
        raise HTTPException(
            status_code=400,
            detail="Invalid file format. Only CSV and Excel files are allowed."
        )
    
    # Check file size (50MB limit)
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)
    
    if file_size > 50 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File size exceeds 50MB limit."
        )
    
    # Generate batch ID
    batch_id = str(uuid.uuid4())
    
    # Save file
    file_extension = Path(file.filename).suffix
    file_path = UPLOAD_DIR / f"{batch_id}{file_extension}"
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Create batch operation record
    batch = BatchOperation(
        id=batch_id,
        user_id=user_id,
        operation_type="customer_upload",
        entity_type="customer",
        file_name=file.filename,
        file_size=file_size,
        status="pending"
    )
    db.add(batch)
    db.commit()
    db.refresh(batch)
    
    # Send to Celery
    process_customer_upload.delay(batch_id, str(file_path), user_id)
    
    return UploadJobResponse(
        batch_id=batch_id,
        status="pending",
        message="File uploaded successfully. Processing in background."
    )

@app.get("/batch/{batch_id}", response_model=BatchStatusResponse)
async def get_batch_status(batch_id: str, db: Session = Depends(get_db)):
    batch = db.query(BatchOperation).filter(BatchOperation.id == batch_id).first()
    
    if not batch:
        raise HTTPException(status_code=404, detail="Batch operation not found")
    
    return BatchStatusResponse(
        id=batch.id,
        user_id=batch.user_id,
        operation_type=batch.operation_type,
        entity_type=batch.entity_type,
        file_name=batch.file_name,
        file_size=batch.file_size,
        status=batch.status,
        total_records=batch.total_records,
        processed_records=batch.processed_records,
        successful_records=batch.successful_records,
        failed_records=batch.failed_records,
        error_details=batch.error_details,
        started_at=batch.started_at,
        completed_at=batch.completed_at,
        created_at=batch.created_at
    )

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

