"""测试 Pydantic 数据模型验证"""

import pytest
from datetime import datetime
from app.models import (
    OCRResult,
    ExtractedField,
    ExtractedFields,
    ComplianceIssue,
    SeverityLevel,
    HealthResponse,
    OCRRequest,
    ExtractionRequest,
    LLMCallRequest,
)


class TestOCRResult:
    """测试 OCRResult 模型"""
    
    @pytest.mark.unit
    def test_valid_ocr_result(self):
        """测试有效的 OCR 结果"""
        result = OCRResult(
            text="测试文本",
            bbox=[10, 20, 100, 120],
            confidence=0.95,
            language="ch",
        )
        
        assert result.text == "测试文本"
        assert result.bbox == [10, 20, 100, 120]
        assert result.confidence == 0.95
        assert result.language == "ch"
    
    @pytest.mark.unit
    def test_ocr_result_confidence_validation(self):
        """测试置信度验证 (0-1)"""
        with pytest.raises(ValueError):
            OCRResult(
                text="测试",
                bbox=[0, 0, 100, 100],
                confidence=1.5,  # 无效：超过 1
                language="ch",
            )
        
        with pytest.raises(ValueError):
            OCRResult(
                text="测试",
                bbox=[0, 0, 100, 100],
                confidence=-0.1,  # 无效：小于 0
                language="ch",
            )
    
    @pytest.mark.unit
    def test_ocr_result_bbox_length(self):
        """测试 bbox 长度"""
        result = OCRResult(
            text="测试",
            bbox=[10, 20, 100, 120],
            confidence=0.95,
        )
        assert len(result.bbox) == 4


class TestExtractedField:
    """测试 ExtractedField 模型"""
    
    @pytest.mark.unit
    def test_valid_extracted_field(self):
        """测试有效的提取字段"""
        field = ExtractedField(
            value="伊利牛奶",
            confidence=0.92,
            source="keyword_match",
        )
        
        assert field.value == "伊利牛奶"
        assert field.confidence == 0.92
        assert field.source == "keyword_match"
    
    @pytest.mark.unit
    def test_field_confidence_range(self):
        """测试字段置信度范围"""
        field_high = ExtractedField(value="测试", confidence=1.0)
        field_low = ExtractedField(value="测试", confidence=0.0)
        
        assert field_high.confidence == 1.0
        assert field_low.confidence == 0.0


class TestExtractedFields:
    """测试 ExtractedFields 聚合模型"""
    
    @pytest.mark.unit
    def test_empty_extracted_fields(self):
        """测试空的提取字段"""
        fields = ExtractedFields()
        
        assert fields.product_name is None
        assert fields.brand is None
        assert fields.ingredients is None
    
    @pytest.mark.unit
    def test_partial_extracted_fields(self):
        """测试部分字段填充"""
        fields = ExtractedFields(
            product_name=ExtractedField(value="纯牛奶", confidence=0.95),
            brand=ExtractedField(value="伊利", confidence=0.92),
        )
        
        assert fields.product_name.value == "纯牛奶"
        assert fields.brand.value == "伊利"
        assert fields.net_content is None
    
    @pytest.mark.unit
    def test_extracted_fields_with_lists(self):
        """测试包含列表的字段"""
        fields = ExtractedFields(
            product_name=ExtractedField(value="纯牛奶", confidence=0.95),
            ingredients=["牛奶", "水", "维生素"],
            allergens=["milk"],
        )
        
        assert len(fields.ingredients) == 3
        assert "牛奶" in fields.ingredients
        assert fields.allergens == ["milk"]


class TestComplianceIssue:
    """测试 ComplianceIssue 模型"""
    
    @pytest.mark.unit
    def test_critical_issue(self):
        """测试关键问题"""
        issue = ComplianceIssue(
            issue_id="allergen_required",
            severity=SeverityLevel.CRITICAL,
            category="Allergen",
            description="缺少过敏原标签",
            suggestion="添加过敏原信息",
        )
        
        assert issue.severity == SeverityLevel.CRITICAL
        assert issue.issue_id == "allergen_required"
    
    @pytest.mark.unit
    def test_all_severity_levels(self):
        """测试所有严重程度级别"""
        for severity in [SeverityLevel.CRITICAL, SeverityLevel.WARNING, SeverityLevel.INFO]:
            issue = ComplianceIssue(
                issue_id="test",
                severity=severity,
                category="Test",
                description="测试问题",
            )
            assert issue.severity == severity
    
    @pytest.mark.unit
    def test_issue_with_evidence(self):
        """测试带证据的问题"""
        issue = ComplianceIssue(
            issue_id="test",
            severity=SeverityLevel.WARNING,
            category="Test",
            description="测试问题",
            evidence_bboxes=[[10, 20, 100, 120], [150, 160, 250, 280]],
        )
        
        assert len(issue.evidence_bboxes) == 2


class TestHealthResponse:
    """测试 HealthResponse 模型"""
    
    @pytest.mark.unit
    def test_health_response(self):
        """测试健康检查响应"""
        response = HealthResponse(
            status="healthy",
            version="0.2.0",
            timestamp=datetime.now(),
            services={"ocr": "ready", "llm": "unavailable"},
        )
        
        assert response.status == "healthy"
        assert response.version == "0.2.0"
        assert response.services["ocr"] == "ready"
    
    @pytest.mark.unit
    def test_health_response_default_status(self):
        """测试默认状态值"""
        response = HealthResponse(
            version="0.2.0",
            timestamp=datetime.now(),
        )
        
        assert response.status == "healthy"


class TestOCRRequest:
    """测试 OCRRequest 模型"""
    
    @pytest.mark.unit
    def test_ocr_request_required_fields(self):
        """测试必需字段"""
        request = OCRRequest(
            image_path="/path/to/image.jpg",
        )
        
        assert request.image_path == "/path/to/image.jpg"
        assert request.use_gpu is False
        assert request.language == "ch"
    
    @pytest.mark.unit
    def test_ocr_request_with_gpu(self):
        """测试 GPU 参数"""
        request = OCRRequest(
            image_path="/path/to/image.jpg",
            use_gpu=True,
            language="en",
        )
        
        assert request.use_gpu is True
        assert request.language == "en"


class TestLLMCallRequest:
    """测试 LLMCallRequest 模型"""
    
    @pytest.mark.unit
    def test_llm_call_request(self):
        """测试 LLM 调用请求"""
        request = LLMCallRequest(
            prompt="分析这个食品标签",
            provider="openai",
            max_tokens=1024,
            temperature=0.2,
        )
        
        assert request.prompt == "分析这个食品标签"
        assert request.provider == "openai"
        assert request.max_tokens == 1024
    
    @pytest.mark.unit
    def test_llm_call_request_defaults(self):
        """测试默认值"""
        request = LLMCallRequest(
            prompt="测试提示",
        )
        
        assert request.max_tokens == 1024
        assert request.temperature == 0.2
        assert request.provider is None


class TestExtractionRequest:
    """测试 ExtractionRequest 模型"""
    
    @pytest.mark.unit
    def test_extraction_request(self, sample_ocr_results):
        """测试提取请求"""
        request = ExtractionRequest(
            ocr_results=sample_ocr_results,
            enable_llm=True,
            llm_provider="openai",
        )
        
        assert len(request.ocr_results) == 5
        assert request.enable_llm is True
        assert request.llm_provider == "openai"
    
    @pytest.mark.unit
    def test_extraction_request_minimal(self, sample_ocr_results):
        """测试最小化请求"""
        request = ExtractionRequest(
            ocr_results=sample_ocr_results,
        )
        
        assert len(request.ocr_results) == 5
        assert request.enable_llm is False


class TestModelSerialization:
    """测试模型序列化和反序列化"""
    
    @pytest.mark.unit
    def test_ocr_result_dict(self):
        """测试 OCRResult 转换为字典"""
        result = OCRResult(
            text="测试",
            bbox=[10, 20, 100, 120],
            confidence=0.95,
        )
        
        result_dict = result.model_dump()
        assert isinstance(result_dict, dict)
        assert result_dict["text"] == "测试"
        assert result_dict["confidence"] == 0.95
    
    @pytest.mark.unit
    def test_model_json_serialization(self):
        """测试模型 JSON 序列化"""
        result = OCRResult(
            text="测试",
            bbox=[10, 20, 100, 120],
            confidence=0.95,
        )
        
        json_str = result.model_dump_json()
        assert isinstance(json_str, str)
        assert "测试" in json_str
        assert "0.95" in json_str
