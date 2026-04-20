from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class UserBase(BaseModel):
    habbo_id: str
    username: str

class UserCreate(UserBase):
    pass

class UserOut(UserBase):
    id: str
    credit_score: int
    balance: float
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ShiftBase(BaseModel):
    user_id: str

class ShiftOut(ShiftBase):
    id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    total_seconds: int
    status: str

    class Config:
        from_attributes = True

class TransactionBase(BaseModel):
    user_id: str
    amount: float
    type: str
    description: Optional[str] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionOut(TransactionBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
