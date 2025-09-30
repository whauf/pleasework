from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, validator
import hashlib

class SurveySubmission(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=13, le=120)
    consent: bool = Field(..., description="Must be true to accept")
    rating: int = Field(..., ge=1, le=5)
    comments: Optional[str] = Field(None, max_length=1000)

    # NEW: extra fields
    user_agent: Optional[str] = None
    submission_id: Optional[str] = None

    @validator("comments")
    def _strip_comments(cls, v):
        return v.strip() if isinstance(v, str) else v

    @validator("consent", pre=True)
    def _must_consent(cls, v):
        if isinstance(v, str):
            v = v.lower() in ("true", "1", "yes", "y")
        if v is not True:
            raise ValueError("consent must be true")
        return v

    @validator("submission_id", always=True, pre=True)
    def _compute_submission_id(cls, v, values):
        if v:
            return v
        email = values.get("email", "")
        timestamp = datetime.utcnow().strftime("%Y%m%d%H")
        return hashlib.sha256(f"{email}{timestamp}".encode()).hexdigest()

    # ✅ Single, correct as_stored method
    def as_stored(self, ip: str):
        data = self.dict()
        # remove raw PII fields before re-inserting hashed ones
        data.pop("email", None)
        data.pop("age", None)

        return StoredSurveyRecord(
            **data,
            email=hashlib.sha256(self.email.encode()).hexdigest(),
            age=hashlib.sha256(str(self.age).encode()).hexdigest(),
            received_at=datetime.utcnow(),
            ip=ip,
        )

class StoredSurveyRecord(BaseModel):
    name: str
    email: str          # hashed value
    age: str            # hashed value
    consent: bool
    rating: int
    comments: Optional[str] = None
    user_agent: Optional[str] = None
    submission_id: str
    received_at: datetime
    ip: str
