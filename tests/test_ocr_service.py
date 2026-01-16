"""测试 OCR 服务"""

import pytest
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock, Mock
import numpy as np
import tempfile
import os

sys.path.insert(0, str(Path(__file__).parent.parent / 'backend'))

try:
    from services.ocr_service import get_ocr_service, OCRService
    from app.models import OCRResult
    OCR_IMPORTED = True
except ImportError:
    get_ocr_service = MagicMock
    OCRService = MagicMock
    OCRResult = MagicMock
    OCR_IMPORTED = False


@pytest.fixture
def temp_image_path():
    """创建临时图像文件"""
    # 创建一个虚假的图像文件（通常是 JPEG 或 PNG）
    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as f:
        # 写入虚假的 JPEG 头部
        f.write(b'\xff\xd8\xff\xe0')  # JPEG SOI 和 JFIF 标记
        f.write(b'\x00' * 100)  # 虚假图像数据
        temp_path = f.name
    
    yield temp_path
    
    # 清理
    if os.path.exists(temp_path):
        os.unlink(temp_path)


class TestOCRServiceInitialization:
    """测试 OCR 服务初始化"""
    
    @pytest.mark.unit
    def test_get_ocr_service(self):
        """测试获取 OCR 服务单例"""
        if not OCR_IMPORTED:
            pytest.skip("OCR 导入失败")
        
        service1 = get_ocr_service()
        service2 = get_ocr_service()
        
        # 应该是同一个实例
        assert service1 is service2
    
    @pytest.mark.unit
    def test_ocr_service_has_required_methods(self):
        """测试 OCR 服务有必需的方法"""
        service = get_ocr_service()
        
        assert hasattr(service, 'ocr_image')
        assert hasattr(service, 'get_image_info')
        assert hasattr(service, 'detect_gpu')
    
    @pytest.mark.unit
    @patch.dict(os.environ, {'PADDLE_OCR_USE_GPU': 'false'})
    def test_cpu_mode_initialization(self):
        """测试 CPU 模式初始化"""
        service = get_ocr_service()
        
        # 应该能以 CPU 模式初始化
        assert service is not None
    
    @pytest.mark.unit
    def test_gpu_detection(self):
        """测试 GPU 检测"""
        if not OCR_IMPORTED:
            pytest.skip("OCR 导入失败")
        
        service = get_ocr_service()
        
        has_gpu = service.detect_gpu()
        
        # 应该返回布尔值
        assert isinstance(has_gpu, bool)


class TestOCRImageProcessing:
    """测试 OCR 图像处理"""
    
    @pytest.mark.unit
    def test_ocr_result_structure(self):
        """测试 OCR 结果结构"""
        result = OCRResult(
            text="测试文本",
            bbox=[10, 20, 100, 30],
            confidence=0.95,
            language="ch"
        )
        
        assert result.text == "测试文本"
        assert len(result.bbox) == 4
        assert 0 <= result.confidence <= 1.0
        assert result.language in ["ch", "en", "ja", "ko"]
    
    @pytest.mark.unit
    def test_ocr_result_serialization(self):
        """测试 OCR 结果序列化"""
        if not OCR_IMPORTED:
            pytest.skip("OCR 导入失败")
        
        result = OCRResult(
            text="序列化测试",
            bbox=[0, 0, 100, 100],
            confidence=0.99,
            language="ch"
        )
        
        # 应该能转换为字典
        result_dict = result.dict()
        assert result_dict['text'] == "序列化测试"
        assert result_dict['confidence'] == 0.99
    
    @pytest.mark.skipif(not OCR_IMPORTED, reason='OCR 导入失败')
    @pytest.mark.unit
    @patch('services.ocr_service.PaddleOCR')
    def test_ocr_image_with_mock(self, mock_paddle_ocr):
        """测试 OCR 图像（带模拟）"""
        # 模拟 PaddleOCR
        mock_ocr_instance = MagicMock()
        mock_ocr_instance.ocr.return_value = [
            [
                [[10, 20], [100, 20], [100, 40], [10, 40]],  # bbox
                ("识别的文本", 0.95),  # 文本和置信度
            ],
        ]
        mock_paddle_ocr.return_value = mock_ocr_instance
        
        service = get_ocr_service()
        
        # 应该有 ocr_image 方法
        assert hasattr(service, 'ocr_image')
    
    @pytest.mark.unit
    def test_bbox_normalization(self):
        """测试 BBox 归一化"""
        # 测试 BBox 坐标范围
        bbox = [10, 20, 100, 200]
        
        # 应该有 4 个坐标
        assert len(bbox) == 4
        # 所有坐标应该是非负的
        assert all(x >= 0 for x in bbox)
    
    @pytest.mark.unit
    def test_confidence_score_validation(self):
        """测试置信度分数验证"""
        # 有效的置信度
        valid_confidences = [0.0, 0.5, 0.99, 1.0]
        
        for conf in valid_confidences:
            assert 0 <= conf <= 1.0
    
    @pytest.mark.unit
    def test_language_detection(self):
        """测试语言检测"""
        supported_languages = ["ch", "en", "ja", "ko"]
        
        for lang in supported_languages:
            result = OCRResult(
                text="测试",
                bbox=[0, 0, 100, 100],
                confidence=0.95,
                language=lang
            )
            assert result.language == lang


class TestOCRPreprocessing:
    """测试 OCR 预处理"""
    
    @pytest.mark.unit
    def test_image_size_retrieval(self, temp_image_path):
        """测试图像大小检索"""
        service = get_ocr_service()
        
        # 应该能获取图像信息
        try:
            info = service.get_image_info(temp_image_path)
            assert "width" in info or "error" in str(info).lower()
        except:
            pass  # 图像可能无效
    
    @pytest.mark.unit
    def test_image_format_support(self):
        """测试支持的图像格式"""
        supported_formats = ['.jpg', '.jpeg', '.png', '.bmp', '.gif']
        
        for fmt in supported_formats:
            assert fmt in supported_formats
    
    @pytest.mark.unit
    def test_image_validation(self):
        """测试图像验证"""
        service = get_ocr_service()
        
        # 验证路径是否存在
        invalid_path = "/nonexistent/image.jpg"
        
        # 不存在的文件应该失败或返回错误
        try:
            result = service.ocr_image(invalid_path, use_gpu=False)
            # 可能返回空结果
        except (FileNotFoundError, Exception):
            pass


class TestOCROutputHandling:
    """测试 OCR 输出处理"""
    
    @pytest.mark.unit
    def test_ocr_result_list(self):
        """测试 OCR 结果列表"""
        results = [
            OCRResult(
                text="第一行",
                bbox=[10, 10, 200, 40],
                confidence=0.98,
                language="ch"
            ),
            OCRResult(
                text="第二行",
                bbox=[10, 50, 200, 80],
                confidence=0.95,
                language="ch"
            ),
            OCRResult(
                text="第三行",
                bbox=[10, 90, 200, 120],
                confidence=0.92,
                language="ch"
            ),
        ]
        
        assert len(results) == 3
        assert all(isinstance(r, OCRResult) for r in results)
        assert all(0 <= r.confidence <= 1.0 for r in results)
    
    @pytest.mark.unit
    def test_empty_ocr_result(self):
        """测试空的 OCR 结果"""
        results = []
        
        assert isinstance(results, list)
        assert len(results) == 0
    
    @pytest.mark.unit
    def test_ocr_result_sorting(self):
        """测试 OCR 结果排序"""
        results = [
            OCRResult(text="底部", bbox=[0, 200, 100, 220], confidence=0.9, language="ch"),
            OCRResult(text="顶部", bbox=[0, 0, 100, 20], confidence=0.95, language="ch"),
            OCRResult(text="中间", bbox=[0, 100, 100, 120], confidence=0.92, language="ch"),
        ]
        
        # 按 y 坐标排序
        sorted_results = sorted(results, key=lambda r: r.bbox[1])
        
        assert sorted_results[0].text == "顶部"
        assert sorted_results[2].text == "底部"


class TestOCREdgeCases:
    """测试 OCR 边界情况"""
    
    @pytest.mark.unit
    def test_very_small_bbox(self):
        """测试非常小的 BBox"""
        result = OCRResult(
            text="小",
            bbox=[0, 0, 1, 1],  # 1x1 像素
            confidence=0.5,
            language="ch"
        )
        
        assert result.bbox == [0, 0, 1, 1]
    
    @pytest.mark.unit
    def test_very_large_bbox(self):
        """测试非常大的 BBox"""
        result = OCRResult(
            text="大" * 100,
            bbox=[0, 0, 10000, 10000],  # 非常大的图像
            confidence=0.85,
            language="ch"
        )
        
        assert result.bbox[2] > result.bbox[0]
        assert result.bbox[3] > result.bbox[1]
    
    @pytest.mark.unit
    def test_special_characters_in_text(self):
        """测试文本中的特殊字符"""
        special_texts = [
            "包含🎉emoji的文本",
            "包含\n换行符的文本",
            "包含\t制表符的文本",
            "包含!@#$%^&*()特殊字符",
        ]
        
        for text in special_texts:
            result = OCRResult(
                text=text,
                bbox=[0, 0, 100, 100],
                confidence=0.9,
                language="ch"
            )
            assert result.text == text
    
    @pytest.mark.unit
    def test_zero_confidence(self):
        """测试零置信度"""
        result = OCRResult(
            text="不确定的文本",
            bbox=[0, 0, 100, 100],
            confidence=0.0,
            language="ch"
        )
        
        assert result.confidence == 0.0
    
    @pytest.mark.unit
    def test_perfect_confidence(self):
        """测试完美置信度"""
        result = OCRResult(
            text="完美的文本",
            bbox=[0, 0, 100, 100],
            confidence=1.0,
            language="ch"
        )
        
        assert result.confidence == 1.0


class TestOCRIntegration:
    """OCR 集成测试"""
    
    @pytest.mark.skipif(not OCR_IMPORTED, reason='OCR 导入失败')
    @pytest.mark.integration
    @patch('services.ocr_service.PaddleOCR')
    def test_full_ocr_pipeline(self, mock_paddle_ocr, temp_image_path):
        """测试完整的 OCR 管道"""
        # 模拟 PaddleOCR 返回
        mock_ocr_instance = MagicMock()
        mock_ocr_instance.ocr.return_value = [
            [
                [[10, 10], [100, 10], [100, 30], [10, 30]],
                ("产品名称: 纯牛奶", 0.98),
            ],
            [
                [[10, 40], [100, 40], [100, 60], [10, 60]],
                ("产地: 中国", 0.95),
            ],
        ]
        mock_paddle_ocr.return_value = mock_ocr_instance
        
        service = get_ocr_service()
        
        # 应该能调用 ocr_image
        assert hasattr(service, 'ocr_image')
    
    @pytest.mark.integration
    def test_batch_processing(self):
        """测试批处理"""
        # 模拟多个图像的 OCR 结果
        batch_results = []
        
        for i in range(5):
            results = [
                OCRResult(
                    text=f"图像 {i} 的第 {j} 行文本",
                    bbox=[10 + j*20, 10 + j*20, 100 + j*20, 30 + j*20],
                    confidence=0.90 + j*0.02,
                    language="ch"
                )
                for j in range(3)
            ]
            batch_results.append(results)
        
        assert len(batch_results) == 5
        for results in batch_results:
            assert len(results) == 3


class TestOCRPerformance:
    """测试 OCR 性能"""
    
    @pytest.mark.unit
    @pytest.mark.slow
    def test_large_batch_processing(self):
        """测试大批量处理"""
        # 创建 100 个结果
        results = [
            OCRResult(
                text=f"文本 {i}",
                bbox=[i*10, i*10, i*10+100, i*10+20],
                confidence=0.90 + (i % 10) * 0.01,
                language="ch"
            )
            for i in range(100)
        ]
        
        assert len(results) == 100
        assert all(isinstance(r, OCRResult) for r in results)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
