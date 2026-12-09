from pydantic import BaseModel, Field


class AddCartRequest(BaseModel):
    product_id: int = Field(ge=1)
    quantity: int = Field(ge=1, le=99)


class UpdateCartRequest(BaseModel):
    quantity: int = Field(ge=1, le=99)


class CartItem(BaseModel):
    id: int
    product_id: int
    product_name: str
    product_image: str | None = None
    price: int = Field(description="Price in cents")
    quantity: int
    subtotal: int = Field(description="Subtotal in cents")
    stock: int


class CartListData(BaseModel):
    items: list[CartItem]
    total: int
    page: int
    size: int
    total_quantity: int
    total_amount: int = Field(description="Total amount in cents")
