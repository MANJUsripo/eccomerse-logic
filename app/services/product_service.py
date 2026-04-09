from app.repositories.product_repo import ProductRepository
from app.schemas.product_schema import ProductCreate, ProductUpdate

class ProductService:
    @staticmethod
    async def get_all_products():
        return await ProductRepository.get_all()

    @staticmethod
    async def get_product_by_id(product_id: str):
        return await ProductRepository.get_by_id(product_id)

    # 🎯 ADD THIS FUNCTION BELOW
    @staticmethod
    async def create_product_from_dict(product_data: dict):
        """Handles data coming from Multipart/Form-data (with images)"""
        return await ProductRepository.create(product_data)

    @staticmethod
    async def create_product(product_in: ProductCreate):
        """Handles standard JSON data"""
        return await ProductRepository.create(product_in.model_dump())

    @staticmethod
    async def update_product(product_id: str, product_in: ProductUpdate):
        return await ProductRepository.update(product_id, product_in.model_dump(exclude_unset=True))

    @staticmethod
    async def delete_product(product_id: str):
        return await ProductRepository.delete(product_id)