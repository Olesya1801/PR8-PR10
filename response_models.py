from pydantic import BaseModel


class UserCreate(BaseModel):
    name: str
    role: str


class RoleCreate(BaseModel):
    name: str


class UserRead(BaseModel):
    id: int
    name: str
    role_id: int | None = None


class RoleRead(BaseModel):
    id: int
    name: str