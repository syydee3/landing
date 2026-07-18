from pydantic import BaseModel, EmailStr, Field

class ContactCreate(BaseModel):

    name: str = Field(..., min_length=2, max_length=50, description="User's name")

    phone: str = Field(..., min_length=10, max_length=20, description="User's phone number")

    email: EmailStr = Field(..., description="User's email")

    comment: str = Field(..., min_length=5, description="User's comment")

class ContactRersponse(BaseModel):
    id: int
    name: str
    email: str
    ai_sentiment: str | None

    class Config:
        from_attributes = True