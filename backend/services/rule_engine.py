"""Rule engine for compliance checking"""

import json
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from difflib import SequenceMatcher
from app.models import ComplianceIssue, SeverityLevel, OCRResult
from utils.logger import logger
from app.config import settings


class Rule:
    """Individual compliance rule"""

    def __init__(self, rule_config: Dict[str, Any]):
        """Initialize a rule from configuration"""
        self.id = rule_config.get("id")
        self.field = rule_config.get("field")
        self.rule_type = rule_config.get("type", "keyword")  # keyword, regex, fuzzy
        self.pattern = rule_config.get("pattern") or rule_config.get("keywords", [])
        self.severity = SeverityLevel(rule_config.get("severity", "warning"))
        self.description = rule_config.get("description")
        self.category = rule_config.get("category", "general")
        self.suggestion = rule_config.get("suggestion")
        self.regulation_reference = rule_config.get("regulation_reference")
        self.enabled = rule_config.get("enabled", True)

    def matches(self, text: str) -> bool:
        """
        Check if text matches this rule

        Args:
            text: Text to check

        Returns:
            True if rule matches
        """
        if not self.enabled or not text:
            return False

        text_lower = text.lower()

        if self.rule_type == "keyword":
            # Keyword matching
            if isinstance(self.pattern, list):
                return any(kw.lower() in text_lower for kw in self.pattern)
            else:
                return str(self.pattern).lower() in text_lower

        elif self.rule_type == "regex":
            # Regular expression matching
            try:
                return bool(re.search(str(self.pattern), text, re.IGNORECASE))
            except re.error as e:
                logger.error(f"Invalid regex in rule {self.id}: {e}")
                return False

        elif self.rule_type == "fuzzy":
            # Fuzzy string matching
            threshold = 0.8
            if isinstance(self.pattern, list):
                for pattern_str in self.pattern:
                    similarity = SequenceMatcher(
                        None, text_lower, str(pattern_str).lower()
                    ).ratio()
                    if similarity >= threshold:
                        return True
            else:
                similarity = SequenceMatcher(
                    None, text_lower, str(self.pattern).lower()
                ).ratio()
                return similarity >= threshold

        return False

    def to_issue(self, evidence_bboxes: List[List[float]] = None) -> ComplianceIssue:
        """Convert rule to a compliance issue"""
        return ComplianceIssue(
            issue_id=self.id,
            severity=self.severity,
            category=self.category,
            description=self.description,
            evidence_bboxes=evidence_bboxes or [],
            suggestion=self.suggestion,
            regulation_reference=self.regulation_reference,
        )


class RuleEngine:
    """
    Rule-based compliance checking engine

    Supports:
    - Keyword matching
    - Regular expression matching
    - Fuzzy string matching
    - Hot-loading of rule configuration
    """

    def __init__(self, rules_path: Optional[str] = None):
        """
        Initialize rule engine

        Args:
            rules_path: Path to rules configuration file
        """
        self.rules_path = rules_path or settings.rules_config_path
        self.rules: Dict[str, Rule] = {}
        self.rule_groups: Dict[str, List[str]] = {}  # Group rules by field
        self.load_rules()

    def load_rules(self) -> bool:
        """
        Load rules from configuration file

        Returns:
            True if rules loaded successfully
        """
        try:
            rules_file = Path(self.rules_path)

            if not rules_file.exists():
                logger.warning(f"Rules file not found: {self.rules_path}")
                return False

            with open(rules_file, "r", encoding="utf-8") as f:
                config = json.load(f)

            self.rules = {}
            self.rule_groups = {}

            rules_list = config.get("rules", [])
            for rule_config in rules_list:
                rule = Rule(rule_config)
                self.rules[rule.id] = rule

                # Group by field
                if rule.field not in self.rule_groups:
                    self.rule_groups[rule.field] = []
                self.rule_groups[rule.field].append(rule.id)

            logger.info(f"Loaded {len(self.rules)} rules from {self.rules_path}")
            return True

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse rules JSON: {e}")
            return False
        except Exception as e:
            logger.error(f"Failed to load rules: {e}")
            return False

    def reload_rules(self) -> bool:
        """
        Reload rules from configuration file (hot-loading)

        Returns:
            True if rules reloaded successfully
        """
        logger.info("Reloading rules...")
        return self.load_rules()

    def evaluate_field(
        self, field_name: str, field_value: str, bboxes: List[List[float]] = None
    ) -> List[ComplianceIssue]:
        """
        Evaluate a single field against applicable rules

        Args:
            field_name: Name of the field being checked
            field_value: Value of the field
            bboxes: Bounding boxes of the field in the image

        Returns:
            List of detected compliance issues
        """
        issues = []

        if field_name not in self.rule_groups:
            return issues

        applicable_rules = self.rule_groups[field_name]

        for rule_id in applicable_rules:
            rule = self.rules[rule_id]

            if rule.matches(field_value):
                issue = rule.to_issue(bboxes or [])
                issues.append(issue)
                logger.debug(
                    f"Rule {rule_id} matched for field '{field_name}': {issue.description}"
                )

        return issues

    def evaluate(
        self, extracted_fields: Dict[str, Any]
    ) -> List[ComplianceIssue]:
        """
        Evaluate all extracted fields against rules

        Args:
            extracted_fields: Dictionary of extracted field values

        Returns:
            List of detected compliance issues
        """
        all_issues = []

        for field_name, field_data in extracted_fields.items():
            if field_data is None:
                continue

            # Handle different field data formats
            if isinstance(field_data, dict):
                field_value = field_data.get("value", "")
                bboxes = [field_data.get("bbox", [])]
            elif isinstance(field_data, str):
                field_value = field_data
                bboxes = []
            elif isinstance(field_data, list):
                # Multiple values (e.g., ingredients, allergens)
                for item in field_data:
                    if isinstance(item, dict):
                        field_value = item.get("value") or item.get("name", "")
                        bboxes = [item.get("bbox", [])]
                    else:
                        field_value = str(item)
                        bboxes = []

                    issues = self.evaluate_field(field_name, field_value, bboxes)
                    all_issues.extend(issues)
                continue
            else:
                continue

            issues = self.evaluate_field(field_name, field_value, bboxes)
            all_issues.extend(issues)

        logger.info(f"Evaluation complete: {len(all_issues)} issues found")
        return all_issues

    def get_rule_stats(self) -> Dict[str, Any]:
        """Get statistics about loaded rules"""
        by_type = {}
        by_severity = {}
        by_field = {}

        for rule in self.rules.values():
            # By type
            by_type[rule.rule_type] = by_type.get(rule.rule_type, 0) + 1

            # By severity
            by_severity[rule.severity.value] = by_severity.get(rule.severity.value, 0) + 1

            # By field
            by_field[rule.field] = by_field.get(rule.field, 0) + 1

        return {
            "total_rules": len(self.rules),
            "by_type": by_type,
            "by_severity": by_severity,
            "by_field": by_field,
        }
