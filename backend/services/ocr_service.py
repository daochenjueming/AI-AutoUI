"""OCR Service - PaddleOCR integration"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any
import time
import torch

from paddleocr import PaddleOCR
from app.models import OCRResult
from app.config import settings
from utils.logger import logger


class OCRService:
    """
    OCR service wrapper for PaddleOCR
    
    Supports:
    - Chinese text recognition
    - Table detection
    - GPU acceleration (optional)
    - Configurable models
    """

    def __init__(self, use_gpu: bool = False, gpu_id: int = 0, lang: str = "ch"):
        """
        Initialize OCR service

        Args:
            use_gpu: Whether to use GPU acceleration
            gpu_id: GPU device ID
            lang: Language code (ch for Chinese, en for English, etc.)
        """
        self.use_gpu = use_gpu
        self.gpu_id = gpu_id
        self.lang = lang
        self.model_name = f"paddleocr_{lang}"

        # Check GPU availability
        if use_gpu:
            try:
                self.use_gpu = torch.cuda.is_available()
                if not self.use_gpu:
                    logger.warning("GPU requested but not available, using CPU")
            except Exception as e:
                logger.warning(f"GPU check failed: {e}, using CPU")
                self.use_gpu = False

        logger.info(
            f"Initializing OCR service - lang: {lang}, GPU: {self.use_gpu}"
        )

        # Initialize PaddleOCR model
        try:
            self.ocr = PaddleOCR(
                use_angle_cls=True,
                lang=lang,
                use_gpu=self.use_gpu,
                gpu_id=gpu_id if self.use_gpu else 0,
                det_model_dir=None,  # Use default model
                rec_model_dir=None,
                cls_model_dir=None,
            )
            logger.info("PaddleOCR model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to initialize PaddleOCR: {e}")
            raise

    @staticmethod
    def normalize_bbox(bbox: List[List[float]]) -> List[float]:
        """
        Normalize PaddleOCR bbox format to [x1, y1, x2, y2]

        PaddleOCR returns: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
        We convert to: [x1, y1, x2, y2]

        Args:
            bbox: Bounding box in PaddleOCR format

        Returns:
            Normalized bbox [x1, y1, x2, y2]
        """
        if not bbox or len(bbox) < 2:
            return [0, 0, 0, 0]

        xs = [point[0] for point in bbox]
        ys = [point[1] for point in bbox]

        x1 = min(xs)
        y1 = min(ys)
        x2 = max(xs)
        y2 = max(ys)

        return [float(x1), float(y1), float(x2), float(y2)]

    def _validate_image(self, image_path: str) -> bool:
        """
        Validate image file exists and is readable

        Args:
            image_path: Path to image file

        Returns:
            True if image is valid
        """
        path = Path(image_path)

        if not path.exists():
            logger.error(f"Image file not found: {image_path}")
            return False

        if not path.is_file():
            logger.error(f"Path is not a file: {image_path}")
            return False

        # Check if file is readable as image
        try:
            img = cv2.imread(image_path)
            if img is None:
                logger.error(f"Failed to read image: {image_path}")
                return False
            return True
        except Exception as e:
            logger.error(f"Image validation error: {e}")
            return False

    def _load_image(self, image_path: str) -> Optional[np.ndarray]:
        """
        Load image from file

        Args:
            image_path: Path to image file

        Returns:
            Image as numpy array or None if failed
        """
        try:
            img = cv2.imread(image_path)
            if img is None:
                logger.error(f"Failed to load image: {image_path}")
                return None

            # Convert BGR to RGB for consistency
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            logger.debug(f"Loaded image: {image_path} ({img_rgb.shape})")
            return img_rgb
        except Exception as e:
            logger.error(f"Error loading image: {e}")
            return None

    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR results

        Args:
            image: Input image

        Returns:
            Preprocessed image
        """
        try:
            # Convert to grayscale for analysis
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

            # Auto-enhance contrast
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)

            # Denoise
            denoised = cv2.fastNlMeansDenoising(enhanced)

            # Convert back to RGB
            result = cv2.cvtColor(denoised, cv2.COLOR_GRAY2RGB)

            logger.debug("Image preprocessing completed")
            return result
        except Exception as e:
            logger.warning(f"Image preprocessing failed: {e}, using original")
            return image

    async def ocr_image(
        self,
        image_path: str,
        preprocess: bool = True,
        return_images: bool = False,
    ) -> Optional[List[OCRResult]]:
        """
        Perform OCR on image

        Args:
            image_path: Path to image file
            preprocess: Whether to preprocess image
            return_images: Whether to return cropped text images

        Returns:
            List of OCRResult objects or None if failed
        """
        start_time = time.time()

        # Validate image
        if not self._validate_image(image_path):
            return None

        # Load image
        image = self._load_image(image_path)
        if image is None:
            return None

        # Preprocess if requested
        if preprocess:
            image = self._preprocess_image(image)

        try:
            # Run OCR
            logger.debug(f"Running OCR on {image_path}")
            results = self.ocr.ocr(image, cls=True)

            # Parse results
            ocr_results = []
            for line in results:
                for word_info in line:
                    bbox, (text, confidence) = word_info

                    # Normalize bbox
                    normalized_bbox = self.normalize_bbox(bbox)

                    ocr_result = OCRResult(
                        text=text,
                        bbox=normalized_bbox,
                        confidence=float(confidence),
                        language=self.lang,
                    )

                    ocr_results.append(ocr_result)

            processing_time = (time.time() - start_time) * 1000
            logger.info(
                f"OCR completed: {len(ocr_results)} text blocks, "
                f"{processing_time:.2f}ms"
            )

            return ocr_results

        except Exception as e:
            logger.error(f"OCR error: {e}")
            return None

    async def extract_text_lines(
        self, image_path: str, min_confidence: float = 0.3
    ) -> Optional[List[str]]:
        """
        Extract full text lines from image (grouped by vertical position)

        Args:
            image_path: Path to image file
            min_confidence: Minimum confidence threshold

        Returns:
            List of text lines or None if failed
        """
        ocr_results = await self.ocr_image(image_path)

        if not ocr_results:
            return None

        # Filter by confidence
        filtered = [r for r in ocr_results if r.confidence >= min_confidence]

        if not filtered:
            return []

        # Group by Y position (within 20 pixels)
        lines: Dict[int, List[Tuple[int, OCRResult]]] = {}
        for result in filtered:
            y_center = int((result.bbox[1] + result.bbox[3]) / 2)

            # Find matching line
            found_line = False
            for line_y in lines:
                if abs(line_y - y_center) < 20:
                    lines[line_y].append((int(result.bbox[0]), result))
                    found_line = True
                    break

            if not found_line:
                lines[y_center] = [(int(result.bbox[0]), result)]

        # Sort and join text
        text_lines = []
        for y_pos in sorted(lines.keys()):
            sorted_words = sorted(lines[y_pos], key=lambda x: x[0])
            line_text = " ".join([text for _, text in sorted_words])
            text_lines.append(line_text)

        logger.debug(f"Extracted {len(text_lines)} text lines")
        return text_lines

    def get_image_info(self, image_path: str) -> Optional[Dict[str, Any]]:
        """
        Get image metadata

        Args:
            image_path: Path to image file

        Returns:
            Dictionary with image information
        """
        image = self._load_image(image_path)
        if image is None:
            return None

        try:
            path = Path(image_path)
            file_size = path.stat().st_size

            return {
                "width": image.shape[1],
                "height": image.shape[0],
                "channels": image.shape[2] if len(image.shape) > 2 else 1,
                "size_bytes": file_size,
                "format": path.suffix.upper(),
            }
        except Exception as e:
            logger.error(f"Error getting image info: {e}")
            return None


# Global OCR service instance
_ocr_service: Optional[OCRService] = None


def get_ocr_service(
    use_gpu: Optional[bool] = None,
    lang: str = "ch",
) -> OCRService:
    """
    Get or create global OCR service instance

    Args:
        use_gpu: Whether to use GPU (None = use config default)
        lang: Language code

    Returns:
        OCRService instance
    """
    global _ocr_service

    if _ocr_service is None:
        use_gpu = use_gpu or settings.ocr_use_gpu
        _ocr_service = OCRService(
            use_gpu=use_gpu,
            gpu_id=settings.ocr_gpu_id,
            lang=lang,
        )

    return _ocr_service


def reset_ocr_service():
    """Reset the global OCR service instance"""
    global _ocr_service
    _ocr_service = None
