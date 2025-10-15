from app.celery_app import celery_app
from app.database import SessionLocal
from app.models import Customer, BatchOperation
import pandas as pd
from datetime import datetime
from sqlalchemy.exc import IntegrityError
import os
import uuid
import json

BATCH_SIZE = 1000

@celery_app.task(bind=True)
def process_customer_upload(self, batch_id: str, file_path: str, user_id: str):
    db = SessionLocal()
    
    try:
        # Update batch status to processing
        batch = db.query(BatchOperation).filter(BatchOperation.id == batch_id).first()
        if not batch:
            return {"error": "Batch operation not found"}
        
        batch.status = "processing"
        batch.started_at = datetime.utcnow()
        db.commit()
        
        # Read file
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
        
        # Validate required columns
        required_columns = ['first_name', 'last_name', 'email']
        if not all(col in df.columns for col in required_columns):
            batch.status = "failed"
            batch.error_details = {
                "error": f"Missing required columns. Required: {required_columns}",
                "found_columns": list(df.columns)
            }
            batch.completed_at = datetime.utcnow()
            db.commit()
            return {"error": batch.error_details}
        
        # Clean data
        df = df.fillna('')
        total_rows = len(df)
        batch.total_records = total_rows
        db.commit()
        
        processed = 0
        successful = 0
        failed = 0
        error_list = []
        
        # Process in batches
        for i in range(0, total_rows, BATCH_SIZE):
            batch_data = df.iloc[i:i + BATCH_SIZE]
            batch_customers = []
            
            for idx, row in batch_data.iterrows():
                try:
                    # Parse source - can be JSON array string or plain string
                    source = None
                    if 'source' in row and row['source'] and str(row['source']).strip():
                        try:
                            source = json.loads(str(row['source']))
                            if not isinstance(source, list):
                                source = [str(source)]
                        except (json.JSONDecodeError, ValueError):
                            # If not valid JSON, treat as single source
                            source = [str(row['source']).strip()]
                    
                    # Parse address_line - can be JSON array string or plain string
                    address_line = None
                    if 'address_line' in row and row['address_line'] and str(row['address_line']).strip():
                        try:
                            address_line = json.loads(str(row['address_line']))
                            if not isinstance(address_line, list):
                                address_line = [str(address_line)]
                        except (json.JSONDecodeError, ValueError):
                            # If not valid JSON, treat as single line
                            address_line = [str(row['address_line']).strip()]
                    
                    # Parse customer_metadata - can be JSON object string or None
                    customer_metadata = None
                    if 'customer_metadata' in row and row['customer_metadata'] and str(row['customer_metadata']).strip():
                        try:
                            customer_metadata = json.loads(str(row['customer_metadata']))
                            if not isinstance(customer_metadata, dict):
                                # If not a dict, create one with the value
                                customer_metadata = {'value': str(customer_metadata)}
                        except (json.JSONDecodeError, ValueError):
                            # If not valid JSON, store as string in metadata
                            customer_metadata = {'raw_value': str(row['customer_metadata']).strip()}
                    
                    customer_data = {
                        'id': str(uuid.uuid4()),
                        'first_name': str(row['first_name']).strip(),
                        'last_name': str(row['last_name']).strip(),
                        'email': str(row['email']).strip().lower(),
                        'phone': str(row.get('phone', '')).strip() if row.get('phone') else None,
                        'source': source,
                        'address_line': address_line,
                        'city': str(row.get('city', '')).strip() if row.get('city') else None,
                        'state': str(row.get('state', '')).strip() if row.get('state') else None,
                        'country': str(row.get('country', '')).strip() if row.get('country') else None,
                        'postal_code': str(row.get('postal_code', '')).strip() if row.get('postal_code') else None,
                        'customer_metadata': customer_metadata,
                        'notes': str(row.get('notes', '')).strip() if row.get('notes') else None,
                        'total_conversations': 0,
                        'user_id': user_id
                    }
                    
                    # Basic validation
                    if not customer_data['first_name'] or not customer_data['last_name'] or not customer_data['email']:
                        failed += 1
                        error_list.append({
                            'row': int(idx) + 1,
                            'email': customer_data['email'],
                            'error': 'Missing required fields'
                        })
                        continue
                    
                    if '@' not in customer_data['email']:
                        failed += 1
                        error_list.append({
                            'row': int(idx) + 1,
                            'email': customer_data['email'],
                            'error': 'Invalid email format'
                        })
                        continue
                    
                    batch_customers.append(Customer(**customer_data))
                except Exception as e:
                    failed += 1
                    error_list.append({
                        'row': int(idx) + 1,
                        'error': str(e)
                    })
            
            # Bulk insert with error handling
            if batch_customers:
                try:
                    db.bulk_save_objects(batch_customers)
                    db.commit()
                    successful += len(batch_customers)
                    processed += len(batch_customers)
                except IntegrityError as e:
                    db.rollback()
                    # Try inserting one by one for this batch
                    for customer in batch_customers:
                        try:
                            db.add(customer)
                            db.commit()
                            successful += 1
                            processed += 1
                        except IntegrityError:
                            db.rollback()
                            failed += 1
                            error_list.append({
                                'email': customer.email,
                                'error': 'Duplicate email or integrity constraint violation'
                            })
                except Exception as e:
                    db.rollback()
                    failed += len(batch_customers)
                    error_list.append({
                        'batch_error': str(e),
                        'affected_rows': len(batch_customers)
                    })
            
            # Update progress
            batch.processed_records = processed
            batch.successful_records = successful
            batch.failed_records = failed
            db.commit()
            
            # Update task progress
            self.update_state(
                state='PROGRESS',
                meta={
                    'processed': processed,
                    'total': total_rows,
                    'successful': successful,
                    'failed': failed
                }
            )
        
        # Mark batch as completed
        batch.status = "completed"
        batch.completed_at = datetime.utcnow()
        
        if error_list:
            # Store only first 100 errors to avoid huge JSON
            batch.error_details = {
                'errors': error_list[:100],
                'total_errors': len(error_list),
                'showing': min(100, len(error_list))
            }
        
        batch.result_data = {
            'summary': f'Successfully imported {successful} customers. {failed} failed.',
            'total_processed': processed
        }
        
        db.commit()
        
        # Clean up file
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return {
            'status': 'completed',
            'successful': successful,
            'failed': failed,
            'total': total_rows
        }
        
    except Exception as e:
        batch = db.query(BatchOperation).filter(BatchOperation.id == batch_id).first()
        if batch:
            batch.status = "failed"
            batch.error_details = {'system_error': str(e)}
            batch.completed_at = datetime.utcnow()
            db.commit()
        
        # Clean up file
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return {'error': str(e)}
    
    finally:
        db.close()
