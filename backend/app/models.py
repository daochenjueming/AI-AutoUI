"""Data models and schemas"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime


class SeverityLevel(str, Enum):
    """Compliance issue severity levels"""
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class ReviewStatus(str, Enum):
    """Review status enum"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_REVIEW = "needs_review"


class OCRResult(BaseModel):
    """OCR recognition result for a single text block"""
    text: str
    bbox: List[float] = Field(..., description="[x1, y1, x2, y2]")
    confidence: float = Field(..., ge=0, le=1)
    language: str = "ch"


class BoundingBox(BaseModel):
    """Bounding box coordinates"""
    x1: float
    y1: float
    x2: float
    y2: float

    def to_list(self) -> List[float]:
        """Convert to [x1, y1, x2, y2] format"""
        return [self.x1, self.y1, self.x2, self.y2]


class FieldValue(BaseModel):
    """Extracted field with evidence"""
    value: str
    bbox: Optional[List[float]] = None
    confidence: float = Field(default=1.0, ge=0, le=1)


class ComplianceIssue(BaseModel):
    """Detected compliance issue"""
    issue_id: str
    severity: SeverityLevel
    category: str
    description: str
    evidence_bboxes: List[List[float]] = []
    suggestion: Optional[str] = None
    regulation_reference: Optional[str] = None


class ExtractedFields(BaseModel):
    """Extracted structured fields from label"""
    product_name: Optional[FieldValue] = None
    brand: Optional[FieldValue] = None
    manufacturer: Optional[FieldValue] = None
    net_content: Optional[FieldValue] = None
    production_date: Optional[FieldValue] = None
    expiration_date: Optional[FieldValue] = None
    ingredients: List[FieldValue] = []
    allergens: List[FieldValue] = []
    nutrition_table: List[Dict[str, Any]] = []
    storage_conditions: Optional[FieldValue] = None
    claims: List[Dict[str, str]] = []


class OCRRequest(BaseModel):
    """Request to perform OCR on an image"""
    image_path: str
    use_gpu: bool = False


class OCRResponse(BaseModel):
    """OCR recognition response"""
    image_path: str
    ocr_results: List[OCRResult]
    processing_time_ms: float
    model_version: str


class ExtractionRequest(BaseModel):
    """Request to extract fields from OCR results"""
    ocr_results: List[OCRResult]
    enable_llm: bool = False
    llm_provider: Optional[str] = None


class ExtractionResponse(BaseModel):
    """Field extraction response"""
    fields: ExtractedFields
    issues: List[ComplianceIssue]
    processing_time_ms: float


class LLMCallRequest(BaseModel):
    """Request to call LLM for analysis"""
    prompt: str
    provider: Optional[str] = None
    model: Optional[str] = None
    max_tokens: int = 1024
    temperature: float = 0.2


class LLMCallResponse(BaseModel):
    """LLM response"""
    result: str
    provider: str
    model: str
    usage: Optional[Dict[str, int]] = None
    processing_time_ms: float


class HealthResponse(BaseModel):
    """Application health check response"""
    status: str = "healthy"
    version: str
    timestamp: datetime
    services: Dict[str, str] = {}


class ActivationRequest(BaseModel):
    """Activation code request"""
    activation_code: str


class ActivationResponse(BaseModel):
    """Activation response"""
    success: bool
    message: str
    expires_at: Optional[datetime] = None
