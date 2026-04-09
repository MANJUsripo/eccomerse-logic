import os
import uuid
import shutil
import logging
from fastapi import APIRouter, Depends, UploadFile, File, Form, status, HTTPException
from typing import List
from app.api.deps import require_role
from app.services.product_service import ProductService
from app.schemas.product_schema import ProductResponse
from bson import ObjectId

router = APIRouter()
logger = logging.getLogger(__name__)

UPLOAD_DIR = "uploads/products"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.get("/", response_model=List[ProductResponse])
async def list_products():
    return await ProductService.get_all_products()

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def add_product(
    name: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    cost_price: float = Form(...),
    stock: int = Form(...),
    category: str = Form(...),
    files: List[UploadFile] = File(...),
    current_user = Depends(require_role(["staff", "manager"]))
):
    image_paths = []
    for file in files:
        file_ext = file.filename.split(".")[-1]
        file_name = f"{uuid.uuid4()}.{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, file_name)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        image_paths.append(f"/uploads/products/{file_name}")

    product_dict = {
        "name": name,
        "description": description,
        "price": price,
        "cost_price": cost_price,
        "stock": stock,
        "category": category,
        "images": image_paths
    }
    
    return await ProductService.create_product_from_dict(product_dict)

# 🎯 NEW: STOCK UPDATE ENDPOINT (PATCH)
@router.patch("/{product_id}/stock")
async def update_stock(
    product_id: str, 
    increment: int, # Pass 1 to increase, -1 to decrease
    current_user = Depends(require_role(["manager", "staff"]))
):
    from app.db.mongodb import db_manager
    try:
        oid = ObjectId(product_id)
        # Use $inc to update the value atomically in MongoDB
        result = await db_manager.db["products"].update_one(
            {"_id": oid},
            {"$inc": {"stock": increment}}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Product not found")
            
        logger.info(f"Stock updated for {product_id} by {increment} units")
        return {"message": "Stock updated"}
    except Exception as e:
        logger.error(f"Stock update error: {e}")
        raise HTTPException(status_code=400, detail="Invalid request")

@router.delete("/{product_id}", status_code=status.HTTP_200_OK)
async def delete_product(
    product_id: str, 
    current_user = Depends(require_role(["manager"]))
):
    from app.db.mongodb import db_manager
    try:
        oid = ObjectId(product_id)
        result = await db_manager.db["products"].delete_one({"_id": oid})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Product not found")
        return {"message": "Product successfully deleted"}
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid Product ID format")

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str):
    product = await ProductService.get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product