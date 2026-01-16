"""Field Extraction Service - Extract structured fields from OCR results"""

import re
from typing import List, Optional, Dict, Tuple, Set
from datetime import datetime

from app.models import OCRResult, ExtractedFields, ExtractedField
from utils.logger import logger


class FieldExtractor:
    """
    Extract structured fields from OCR results
    
    Extracts:
    - Product name
    - Brand
    - Ingredients list
    - Allergens
    - Production date
    - Expiration date
    - Net content
    - Nutrition facts table
    - Health claims
    """

    # Common Chinese date formats
    DATE_PATTERNS = [
        r"(\d{4})[年\-](\d{1,2})[月\-](\d{1,2})[日]?",  # 2024年1月1日 or 2024-1-1
        r"(\d{2})[年\-](\d{1,2})[月\-](\d{1,2})[日]?",   # 24年1月1日
        r"(\d{4})(\d{2})(\d{2})",                       # 20240101
    ]

    # Common allergen keywords (Chinese)
    ALLERGENS = {
        "花生": "peanut",
        "坚果": "tree nuts",
        "牛奶": "milk",
        "鸡蛋": "egg",
        "鱼": "fish",
        "海鲜": "shellfish",
        "虾": "shrimp",
        "贝": "mollusks",
        "芝麻": "sesame",
        "大豆": "soy",
        "麦麸": "wheat",
        "粮食": "grain",
    }

    # Common keywords for identifying sections
    KEYWORDS = {
        "product_name": ["产品名称", "商品名", "品名"],
        "brand": ["品牌", "厂家", "商标", "生产商"],
        "ingredients": ["成分", "配料", "原料成分", "主要成分"],
        "allergen": ["过敏", "含有", "包含", "乳糖", "花生"],
        "net_content": ["净含量", "规格", "容量", "重量", "克"],
        "production_date": ["生产日期", "制造日期", "出厂日期", "生产"],
        "expiration_date": ["保质期", "失效期", "有效期", "过期", "到期"],
        "nutrition": ["营养", "营养成分表", "成分表", "营养信息"],
        "storage": ["储存", "保存", "存放", "冷藏", "阴凉"],
    }

    def __init__(self):
        """Initialize field extractor"""
        logger.info("Initializing FieldExtractor")

    @staticmethod
    def _calculate_confidence(
        text_results: List[OCRResult], start_idx: int, end_idx: int
    ) -> float:
        """
        Calculate confidence for a field based on OCR confidence

        Args:
            text_results: List of OCR results
            start_idx: Start index in results
            end_idx: End index (exclusive)

        Returns:
            Average confidence (0-1)
        """
        if start_idx >= len(text_results) or start_idx >= end_idx:
            return 0.0

        relevant_results = text_results[start_idx : min(end_idx, len(text_results))]
        if not relevant_results:
            return 0.0

        avg_confidence = sum(r.confidence for r in relevant_results) / len(
            relevant_results
        )
        return float(avg_confidence)

    @staticmethod
    def _extract_bbox_from_results(
        text_results: List[OCRResult], start_idx: int, end_idx: int
    ) -> List[List[float]]:
        """
        Extract bounding boxes for a field span

        Args:
            text_results: List of OCR results
            start_idx: Start index
            end_idx: End index (exclusive)

        Returns:
            List of bounding boxes
        """
        bboxes = []
        for i in range(start_idx, min(end_idx, len(text_results))):
            bboxes.append(text_results[i].bbox)
        return bboxes

    def extract_product_name(
        self, text_results: List[OCRResult], full_text: str
    ) -> Optional[ExtractedField]:
        """
        Extract product name

        Product names usually appear:
        - At the top of the label
        - Near "产品名称" label
        - Largest text on label

        Args:
            text_results: OCR results
            full_text: Combined text from OCR

        Returns:
            ExtractedField or None
        """
        # Method 1: Look for "产品名称" keyword
        for keyword in self.KEYWORDS["product_name"]:
            idx = full_text.find(keyword)
            if idx != -1:
                # Product name usually after keyword
                start = idx + len(keyword)
                next_text = full_text[start : start + 30]

                # Extract until newline or next keyword
                match = re.match(r"[:：\s]*([^,，\n]+)", next_text)
                if match:
                    product_name = match.group(1).strip()
                    if len(product_name) > 2:
                        return ExtractedField(
                            value=product_name,
                            confidence=0.8,
                            source="keyword_match",
                        )

        # Method 2: First non-empty text (usually product name)
        if text_results:
            first_text = text_results[0].text.strip()
            if len(first_text) > 2:
                return ExtractedField(
                    value=first_text,
                    confidence=0.5,
                    source="first_text",
                )

        return None

    def extract_brand(
        self, text_results: List[OCRResult], full_text: str
    ) -> Optional[ExtractedField]:
        """
        Extract brand name

        Args:
            text_results: OCR results
            full_text: Combined text from OCR

        Returns:
            ExtractedField or None
        """
        for keyword in self.KEYWORDS["brand"]:
            idx = full_text.find(keyword)
            if idx != -1:
                start = idx + len(keyword)
                next_text = full_text[start : start + 30]

                match = re.match(r"[:：\s]*([^,，\n]+)", next_text)
                if match:
                    brand = match.group(1).strip()
                    if len(brand) > 1:
                        return ExtractedField(
                            value=brand,
                            confidence=0.8,
                            source="keyword_match",
                        )

        return None

    def extract_net_content(
        self, text_results: List[OCRResult], full_text: str
    ) -> Optional[ExtractedField]:
        """
        Extract net content/weight

        Common patterns:
        - 净含量: 250g
        - 规格: 250ml
        - 250克, 1000g

        Args:
            text_results: OCR results
            full_text: Combined text from OCR

        Returns:
            ExtractedField or None
        """
        # Pattern: number + unit
        patterns = [
            r"(\d+(?:\.\d+)?)\s*(g|克|kg|毫升|ml|L|升|件|盒|袋)",
        ]

        for pattern in patterns:
            matches = re.finditer(pattern, full_text, re.IGNORECASE)
            for match in matches:
                content = match.group(0).strip()
                return ExtractedField(
                    value=content,
                    confidence=0.85,
                    source="regex_match",
                )

        return None

    def extract_dates(
        self, text_results: List[OCRResult], full_text: str
    ) -> Tuple[Optional[ExtractedField], Optional[ExtractedField]]:
        """
        Extract production and expiration dates

        Args:
            text_results: OCR results
            full_text: Combined text from OCR

        Returns:
            Tuple of (production_date, expiration_date) or (None, None)
        """
        production_date = None
        expiration_date = None

        # Try to find date after "生产日期" or "保质期"
        for keyword in self.KEYWORDS["production_date"]:
            idx = full_text.find(keyword)
            if idx != -1:
                next_text = full_text[idx : idx + 50]
                for pattern in self.DATE_PATTERNS:
                    match = re.search(pattern, next_text)
                    if match:
                        date_str = match.group(0)
                        production_date = ExtractedField(
                            value=date_str,
                            confidence=0.9,
                            source="keyword_match",
                        )
                        break

        for keyword in self.KEYWORDS["expiration_date"]:
            idx = full_text.find(keyword)
            if idx != -1:
                next_text = full_text[idx : idx + 50]
                for pattern in self.DATE_PATTERNS:
                    match = re.search(pattern, next_text)
                    if match:
                        date_str = match.group(0)
                        expiration_date = ExtractedField(
                            value=date_str,
                            confidence=0.9,
                            source="keyword_match",
                        )
                        break

        return production_date, expiration_date

    def extract_ingredients(
        self, text_results: List[OCRResult], full_text: str
    ) -> Optional[List[str]]:
        """
        Extract ingredient list

        Args:
            text_results: OCR results
            full_text: Combined text from OCR

        Returns:
            List of ingredients or None
        """
        for keyword in self.KEYWORDS["ingredients"]:
            idx = full_text.find(keyword)
            if idx != -1:
                # Extract text after keyword until next section
                start = idx + len(keyword)
                next_section_idx = full_text.find("\n", start)
                if next_section_idx == -1:
                    ingredient_text = full_text[start : start + 200]
                else:
                    ingredient_text = full_text[start:next_section_idx]

                # Split by common delimiters
                ingredients = re.split(r"[,，；;、]", ingredient_text)
                ingredients = [
                    ing.strip()
                    for ing in ingredients
                    if ing.strip() and len(ing.strip()) > 1
                ]

                if ingredients:
                    return ingredients

        return None

    def extract_allergens(
        self, text_results: List[OCRResult], full_text: str
    ) -> Optional[List[str]]:
        """
        Extract allergen information

        Args:
            text_results: OCR results
            full_text: Combined text from OCR

        Returns:
            List of allergens or None
        """
        found_allergens: Set[str] = set()

        # Search for allergen keywords
        for chinese_allergen, english_name in self.ALLERGENS.items():
            if chinese_allergen in full_text:
                found_allergens.add(english_name)

        if found_allergens:
            return list(found_allergens)

        return None

    def extract_health_claims(
        self, text_results: List[OCRResult], full_text: str
    ) -> Optional[List[str]]:
        """
        Extract health claims from label

        Common claims:
        - 无糖, 低脂, 无添加
        - 天然, 有机
        - 高钙, 富含

        Args:
            text_results: OCR results
            full_text: Combined text from OCR

        Returns:
            List of health claims or None
        """
        claims_keywords = [
            "无糖",
            "低脂",
            "无添加",
            "天然",
            "有机",
            "高钙",
            "富含",
            "低钠",
            "无防腐",
            "0添加",
        ]

        found_claims = [claim for claim in claims_keywords if claim in full_text]

        if found_claims:
            return found_claims

        return None

    async def extract_fields(
        self, ocr_results: List[OCRResult]
    ) -> ExtractedFields:
        """
        Extract all fields from OCR results

        Args:
            ocr_results: List of OCRResult from OCR service

        Returns:
            ExtractedFields with all extracted data
        """
        if not ocr_results:
            logger.warning("No OCR results provided for field extraction")
            return ExtractedFields()

        # Combine all OCR text
        full_text = " ".join(result.text for result in ocr_results)

        logger.debug(f"Extracting fields from {len(ocr_results)} OCR results")

        # Extract each field
        product_name = self.extract_product_name(ocr_results, full_text)
        brand = self.extract_brand(ocr_results, full_text)
        net_content = self.extract_net_content(ocr_results, full_text)
        production_date, expiration_date = self.extract_dates(ocr_results, full_text)
        ingredients = self.extract_ingredients(ocr_results, full_text)
        allergens = self.extract_allergens(ocr_results, full_text)
        health_claims = self.extract_health_claims(ocr_results, full_text)

        extracted = ExtractedFields(
            product_name=product_name,
            brand=brand,
            net_content=net_content,
            production_date=production_date,
            expiration_date=expiration_date,
            ingredients=ingredients,
            allergens=allergens,
            health_claims=health_claims,
            raw_ocr_results=ocr_results,
        )

        logger.info(
            f"Field extraction completed: "
            f"product={product_name.value if product_name else 'None'}, "
            f"ingredients={len(ingredients) if ingredients else 0}, "
            f"allergens={len(allergens) if allergens else 0}"
        )

        return extracted


# Global field extractor instance
_field_extractor: Optional[FieldExtractor] = None


def get_field_extractor() -> FieldExtractor:
    """
    Get or create global field extractor instance

    Returns:
        FieldExtractor instance
    """
    global _field_extractor

    if _field_extractor is None:
        _field_extractor = FieldExtractor()

    return _field_extractor
