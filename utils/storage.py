import boto3
import uuid
import io
from PIL import Image
from fastapi import UploadFile, HTTPException
from core.config import settings


ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_SIZE_BYTES = 5 * 1024 * 1024  # 5MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


class StorageManager:
    """S3-based storage manager for file uploads"""
    
    def __init__(self):
        self.s3_client = None
        self.enabled = bool(settings.AWS_ACCESS_KEY_ID and settings.AWS_S3_BUCKET)
    
    def _get_client(self):
        """Get or create S3 client"""
        if self.s3_client is None:
            self.s3_client = boto3.client(
                "s3",
                region_name=settings.AWS_S3_REGION,
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            )
        return self.s3_client
    
    def _validate_file(self, file: UploadFile):
        """Validate file type and size"""
        # Check file size
        file.file.seek(0, 2)
        size = file.file.tell()
        file.file.seek(0)
        
        if size > MAX_SIZE_BYTES:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size is {MAX_SIZE_BYTES // (1024*1024)}MB"
            )
        
        # Check content type
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_TYPES)}"
            )
    
    def _get_extension(self, filename: str) -> str:
        """Get file extension"""
        import os
        return os.path.splitext(filename)[1].lower()
    
    async def upload_product_image(self, file: UploadFile, product_id: int) -> str:
        """Upload product image to S3"""
        if not self.enabled:
            # Return a placeholder URL for development
            return f"https://via.placeholder.com/400x400?text=Product+{product_id}"
        
        self._validate_file(file)
        
        try:
            # Read file content
            content = await file.read()
            
            # Process image
            img = Image.open(io.BytesIO(content))
            img.thumbnail((1200, 1200))
            
            # Convert to WebP for optimization
            output = io.BytesIO()
            img.save(output, format="WEBP", quality=85)
            output.seek(0)
            
            # Generate unique filename
            extension = ".webp"
            key = f"products/{product_id}/{uuid.uuid4().hex}{extension}"
            
            # Upload to S3
            client = self._get_client()
            client.put_object(
                Bucket=settings.AWS_S3_BUCKET,
                Key=key,
                Body=output,
                ContentType="image/webp",
                ACL="public-read",
            )
            
            # Return public URL
            return f"https://{settings.AWS_S3_BUCKET}.s3.{settings.AWS_S3_REGION}.amazonaws.com/{key}"
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")
    
    async def upload_review_image(self, file: UploadFile, review_id: int) -> str:
        """Upload review image to S3"""
        if not self.enabled:
            return f"https://via.placeholder.com/400x400?text=Review+{review_id}"
        
        self._validate_file(file)
        
        try:
            content = await file.read()
            
            img = Image.open(io.BytesIO(content))
            img.thumbnail((800, 800))
            
            output = io.BytesIO()
            img.save(output, format="WEBP", quality=80)
            output.seek(0)
            
            extension = ".webp"
            key = f"reviews/{review_id}/{uuid.uuid4().hex}{extension}"
            
            client = self._get_client()
            client.put_object(
                Bucket=settings.AWS_S3_BUCKET,
                Key=key,
                Body=output,
                ContentType="image/webp",
                ACL="public-read",
            )
            
            return f"https://{settings.AWS_S3_BUCKET}.s3.{settings.AWS_S3_REGION}.amazonaws.com/{key}"
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")
    
    async def delete_file(self, url: str) -> bool:
        """Delete file from S3"""
        if not self.enabled:
            return True
        
        try:
            # Extract key from URL
            key = url.split(f"{settings.AWS_S3_BUCKET}.s3.{settings.AWS_S3_REGION}.amazonaws.com/")[-1]
            
            client = self._get_client()
            client.delete_object(
                Bucket=settings.AWS_S3_BUCKET,
                Key=key
            )
            return True
        except Exception:
            return False


storage_manager = StorageManager()
