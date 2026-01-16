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


class ExtractedField(BaseModel):
    """Single extracted field with confidence and source"""
    value: str
    confidence: float = Field(default=0.5, ge=0, le=1)
    source: str = "unknown"  # e.g., "keyword_match", "regex_match", "first_text"
    bbox: Optional[List[List[float]]] = None  # Multiple bboxes if multi-word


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
    product_name: Optional[ExtractedField] = None
    brand: Optional[ExtractedField] = None
    manufacturer: Optional[ExtractedField] = None
    net_content: Optional[ExtractedField] = None
    production_date: Optional[ExtractedField] = None
    expiration_date: Optional[ExtractedField] = None
    ingredients: Optional[List[str]] = None
    allergens: Optional[List[str]] = None
    nutrition_table: List[Dict[str, Any]] = []
    storage_conditions: Optional[ExtractedField] = None
    health_claims: Optional[List[str]] = None
    raw_ocr_results: Optional[List[OCRResult]] = None  # For reference


class OCRRequest(BaseModel):
    """Request to perform OCR on an image"""
    image_path: str
    use_gpu: bool = False
    language: Optional[str] = "ch"
    preprocess: bool = True


class OCRResponse(BaseModel):
    """OCR recognition response"""
    success: bool = True
    image_path: str
    ocr_results: List[OCRResult]
    result_count: int = 0
    image_info: Optional[Dict[str, Any]] = None
    processing_time_ms: float = 0.0


class ExtractionRequest(BaseModel):
    """Request to extract fields from OCR results"""
    ocr_results: List[OCRResult]
    enable_llm: bool = False
    llm_provider: Optional[str] = None


class ExtractionResponse(BaseModel):
    """Field extraction response"""
    success: bool = True
    extracted_fields: ExtractedFields
    ocr_result_count: int = 0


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
