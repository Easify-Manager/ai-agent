import aiohttp
import asyncio
from typing import Dict, List, Optional, Any
from pydantic import BaseModel


class Product(BaseModel):
    product_id: str
    photo_url: str
    name: str
    description: str
    price: float
    quantity: int


class ProductsResponse(BaseModel):
    products: List[Product]
    total: int
    page: int
    limit: int
    total_pages: int


class SaleRequest(BaseModel):
    product_id: str
    quantity: int
    price: float


class SaleResponse(BaseModel):
    sale_id: str
    product_id: str
    quantity: int
    price: float
    total: float
    created_at: str


class BackendClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def _get_session(self) -> aiohttp.ClientSession:
        if not self.session:
            self.session = aiohttp.ClientSession()
        return self.session

    async def get_products(
        self,
        page: int = 1,
        limit: int = 10,
        search: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None
    ) -> ProductsResponse:
        """Get list of products with pagination and filters."""
        session = await self._get_session()
        
        params = {
            "page": page,
            "limit": limit
        }
        
        if search:
            params["search"] = search
        if min_price is not None:
            params["min_price"] = min_price
        if max_price is not None:
            params["max_price"] = max_price

        try:
            async with session.get(f"{self.base_url}/products", params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return ProductsResponse(**data)
                else:
                    error_text = await response.text()
                    raise Exception(f"Backend API error: {response.status} - {error_text}")
        except aiohttp.ClientError as e:
            raise Exception(f"Network error: {str(e)}")

    async def create_sale(
        self,
        product_id: str,
        quantity: int,
        price: float
    ) -> SaleResponse:
        """Create a new sale record."""
        session = await self._get_session()
        
        sale_data = SaleRequest(
            product_id=product_id,
            quantity=quantity,
            price=price
        )

        try:
            async with session.post(
                f"{self.base_url}/sales",
                json=sale_data.dict()
            ) as response:
                if response.status == 201:
                    data = await response.json()
                    return SaleResponse(**data)
                else:
                    error_text = await response.text()
                    raise Exception(f"Backend API error: {response.status} - {error_text}")
        except aiohttp.ClientError as e:
            raise Exception(f"Network error: {str(e)}")

    async def close(self):
        """Close the HTTP session."""
        if self.session:
            await self.session.close()
            self.session = None
