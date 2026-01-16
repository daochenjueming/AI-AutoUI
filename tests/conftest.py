"""Pytest conftest - 测试框架配置和 fixtures"""

import pytest
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# 添加项目根目录到 Python 路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'backend'))

try:
    from app.config import settings
    from app.models import (
        OCRResult,
        ExtractedField,
        ExtractedFields,
        ComplianceIssue,
        SeverityLevel,
    )
except (ImportError, ModuleNotFoundError):
    # 如果导入失败，使用基础定义
    from pydantic import BaseModel
    from typing import Optional, List
    
    class ExtractedField(BaseModel):
        value: Optional[str] = None
        confidence: float = 0.0
        source: Optional[str] = None
    
    class OCRResult(BaseModel):
        text: str
        bbox: List[int]
        confidence: float
        language: str = "ch"
    
    class ExtractedFields(BaseModel):
        product_name: Optional[ExtractedField] = None
        brand: Optional[ExtractedField] = None
        net_content: Optional[ExtractedField] = None
        production_date: Optional[ExtractedField] = None
        expiration_date: Optional[ExtractedField] = None
        ingredients: Optional[List[str]] = None
        allergens: Optional[List[str]] = None
        health_claims: Optional[List[str]] = None
    
    class SeverityLevel:
        CRITICAL = "critical"
        WARNING = "warning"
        INFO = "info"
    
    class ComplianceIssue(BaseModel):
        issue_id: str
        severity: str
        category: str
        description: str
        suggestion: str
        regulation_reference: Optional[str] = None
    
    settings = None


@pytest.fixture(scope="session")
def test_data_dir():
    """测试数据目录"""
    return Path(__file__).parent / "data"


@pytest.fixture
def sample_ocr_results():
    """样本 OCR 结果"""
    return [
        OCRResult(
            text="产品名称：纯牛奶",
            bbox=[10, 20, 100, 40],
            confidence=0.95,
            language="ch",
        ),
        OCRResult(
            text="品牌：伊利",
            bbox=[10, 50, 100, 70],
            confidence=0.92,
            language="ch",
        ),
        OCRResult(
            text="净含量：250ml",
            bbox=[10, 80, 100, 100],
            confidence=0.88,
            language="ch",
        ),
        OCRResult(
            text="生产日期：2024-01-01",
            bbox=[10, 110, 150, 130],
            confidence=0.90,
            language="ch",
        ),
        OCRResult(
            text="成分表：牛奶、水",
            bbox=[10, 140, 150, 160],
            confidence=0.85,
            language="ch",
        ),
    ]


@pytest.fixture
def sample_extracted_fields():
    """样本提取字段"""
    return ExtractedFields(
        product_name=ExtractedField(
            value="纯牛奶",
            confidence=0.95,
            source="keyword_match",
        ),
        brand=ExtractedField(
            value="伊利",
            confidence=0.92,
            source="keyword_match",
        ),
        net_content=ExtractedField(
            value="250ml",
            confidence=0.88,
            source="regex_match",
        ),
        production_date=ExtractedField(
            value="2024-01-01",
            confidence=0.90,
            source="keyword_match",
        ),
        ingredients=["牛奶", "水"],
        allergens=["milk"],
    )


@pytest.fixture
def sample_compliance_issues():
    """样本合规性问题"""
    return [
        ComplianceIssue(
            issue_id="allergen_label_required",
            severity=SeverityLevel.CRITICAL,
            category="Allergen",
            description="未找到明确的过敏原标签",
            suggestion="在标签上清晰标注含有牛奶",
            regulation_reference="GB 7718-2011",
        ),
        ComplianceIssue(
            issue_id="expiration_date_required",
            severity=SeverityLevel.WARNING,
            category="Date",
            description="未找到失效日期信息",
            suggestion="添加保质期或失效日期",
            regulation_reference="GB 7718-2011",
        ),
    ]


@pytest.fixture
def mock_settings():
    """模拟配置"""
    with patch('app.config.settings') as mock:
        mock.app_name = "食品标签审核助手"
        mock.app_version = "0.2.0"
        mock.backend_host = "127.0.0.1"
        mock.backend_port = 8000
        mock.ocr_use_gpu = False
        mock.log_level = "INFO"
        yield mock


@pytest.fixture
def mock_logger():
    """模拟日志"""
    with patch('utils.logger.logger') as mock:
        yield mock


@pytest.fixture
def mock_keyring():
    """模拟 keyring"""
    with patch('keyring.get_password') as mock_get, \
         patch('keyring.set_password') as mock_set, \
         patch('keyring.delete_password') as mock_delete:
        
        mock_get.return_value = "test-api-key"
        yield {
            'get': mock_get,
            'set': mock_set,
            'delete': mock_delete,
        }


@pytest.fixture
def mock_paddle_ocr():
    """模拟 PaddleOCR"""
    with patch('paddleocr.PaddleOCR') as mock:
        instance = MagicMock()
        
        def mock_ocr_result(image):
            # 返回模拟的 OCR 结果
            return [[
                (
                    [[10, 20], [100, 20], [100, 40], [10, 40]],
                    ("产品名称", 0.95),
                ),
                (
                    [[10, 50], [100, 50], [100, 70], [10, 70]],
                    ("纯牛奶", 0.92),
                ),
            ]]
        
        instance.ocr = mock_ocr_result
        mock.return_value = instance
        yield mock


@pytest.fixture
def temp_db(tmp_path):
    """临时数据库"""
    db_path = tmp_path / "test.db"
    yield str(db_path)


@pytest.fixture
def temp_activation_file(tmp_path):
    """临时激活文件"""
    activation_file = tmp_path / "activation.json"
    return activation_file


# 自动清理 fixture
@pytest.fixture(autouse=True)
def cleanup():
    """自动清理测试后的资源"""
    yield
    # 清理逻辑（如需要）
    pass
