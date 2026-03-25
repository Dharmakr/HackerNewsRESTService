from pydantic import BaseModel

# --- Article Schemas ---
class ArticleResponse(BaseModel):
    id: int
    title: str
    link: str

    class Config:
        from_attributes = True # Allows Pydantic to read SQLAlchemy models

# --- User Schemas ---
class UserCreate(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
