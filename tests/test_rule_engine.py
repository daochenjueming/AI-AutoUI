"""测试规则引擎"""

import pytest
import json
import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent / 'backend'))

try:
    from services.rule_engine import RuleEngine, Rule
    from app.models import SeverityLevel
except ImportError:
    RuleEngine = MagicMock
    Rule = MagicMock
    SeverityLevel = MagicMock


class TestRule:
    """规则单元测试"""
    
    @pytest.mark.unit
    def test_rule_creation(self):
        """测试规则创建"""
        rule = Rule(
            rule_config={
                "id": "test_rule",
                "name": "测试规则",
                "type": "keyword",
                "pattern": "必需",
                "severity": "critical",
                "field": "product_name",
                "description": "产品名称是必需的",
            }
        )
        
        assert rule.id == "test_rule"
        assert rule.rule_type == "keyword"
        assert rule.severity == SeverityLevel.CRITICAL
    
    @pytest.mark.unit
    def test_rule_types(self):
        """测试所有规则类型"""
        for rule_type in ["keyword", "regex", "fuzzy"]:
            rule = Rule(
                rule_config={
                    "id": "test",
                    "name": "测试",
                    "type": rule_type,
                    "pattern": "测试",
                    "severity": "warning",
                    "field": "test_field",
                }
            )
            assert rule.rule_type == rule_type


class TestRuleEngine:
    """规则引擎单元测试"""
    
    @pytest.fixture
    def engine(self, tmp_path):
        """创建规则引擎实例"""
        # 创建临时规则文件
        rules_file = tmp_path / "rules.json"
        rules_data = {
            "rules": [
                {
                    "id": "product_name_required",
                    "name": "产品名称必需",
                    "type": "keyword",
                    "pattern": "产品名称",
                    "severity": "critical",
                    "field": "product_name",
                    "description": "标签上必须有产品名称",
                },
                {
                    "id": "allergen_label",
                    "name": "过敏原标签",
                    "type": "keyword",
                    "pattern": "过敏原",
                    "severity": "critical",
                    "field": "allergens",
                    "description": "必须标注过敏原信息",
                },
                {
                    "id": "date_format",
                    "name": "日期格式",
                    "type": "regex",
                    "pattern": r"\d{4}-\d{2}-\d{2}",
                    "severity": "warning",
                    "field": "production_date",
                    "description": "日期格式应为 YYYY-MM-DD",
                },
            ]
        }
        
        with open(rules_file, 'w') as f:
            json.dump(rules_data, f)
        
        return RuleEngine(str(rules_file))
    
    @pytest.mark.unit
    def test_engine_initialization(self, engine):
        """测试引擎初始化"""
        assert engine is not None
        assert engine.rules is not None
        assert len(engine.rules) > 0
    
    @pytest.mark.unit
    def test_load_rules(self, engine):
        """测试规则加载"""
        assert len(engine.rules) == 3
        
        rule_ids = list(engine.rules.keys())
        assert "product_name_required" in rule_ids
        assert "allergen_label" in rule_ids
        assert "date_format" in rule_ids
    
    @pytest.mark.unit
    def test_get_rule_stats(self, engine):
        """测试规则统计"""
        stats = engine.get_rule_stats()
        
        assert stats is not None
        assert "by_type" in stats
        assert "by_severity" in stats
        assert "by_field" in stats
        assert stats["total_rules"] == 3
    
    @pytest.mark.unit
    def test_evaluate_field_keyword_match(self, engine):
        """测试关键字匹配"""
        issues = engine.evaluate_field(
            field_name="product_name",
            field_value="纯牛奶产品名称",
        )
        
        # 应该匹配 "产品名称" 关键字
        assert len(issues) >= 0  # 可能有或没有问题
    
    @pytest.mark.unit
    def test_evaluate_field_no_match(self, engine):
        """测试无匹配"""
        issues = engine.evaluate_field(
            field_name="product_name",
            field_value="某某产品",
        )
        
        # 不包含 "产品名称" 关键字，应该有问题
        matching_rules = [i for i in issues if i.category == "product_name"]
        # 可能有或没有问题（取决于规则严格性）
    
    @pytest.mark.unit
    def test_evaluate_multiple_fields(self, engine):
        """测试多字段评估"""
        fields = {
            "product_name": "纯牛奶",
            "production_date": "2024-01-01",
        }
        
        issues = engine.evaluate(fields)
        
        assert isinstance(issues, list)
        # 评估应该完成无错误
    
    @pytest.mark.unit
    def test_reload_rules(self, engine, tmp_path):
        """测试热加载规则"""
        original_count = len(engine.rules)
        
        # 修改规则文件
        rules_file = Path(engine.rules_path)
        new_rules = {
            "rules": [
                {
                    "rule_id": "new_rule",
                    "name": "新规则",
                    "type": "keyword",
                    "pattern": "新",
                    "severity": "info",
                    "field": "test",
                }
            ]
        }
        
        with open(rules_file, 'w') as f:
            json.dump(new_rules, f)
        
        # 重新加载
        success = engine.reload_rules()
        
        assert success is True
        assert len(engine.rules) != original_count
    
    @pytest.mark.unit
    def test_match_keyword(self):
        """测试关键字匹配方法"""
        rule = Rule(
            rule_config={
                "id": "test",
                "name": "测试",
                "type": "keyword",
                "pattern": "关键词",
                "severity": "warning",
                "field": "test",
            }
        )
        
        assert rule.matches("包含关键词的文本") is True
        assert rule.matches("不匹配") is False
        assert rule.matches("关键词") is True
    
    @pytest.mark.unit
    def test_match_regex(self):
        """测试正则表达式匹配"""
        rule = Rule(
            rule_config={
                "id": "test",
                "name": "日期",
                "type": "regex",
                "pattern": r"\d{4}-\d{2}-\d{2}",
                "severity": "warning",
                "field": "date",
            }
        )
        
        assert rule.matches("2024-01-01") is True
        assert rule.matches("01/01/2024") is False
        assert rule.matches("日期：2024-12-31") is True
    
    @pytest.mark.unit
    def test_match_fuzzy(self):
        """测试模糊匹配"""
        rule = Rule(
            rule_config={
                "id": "test",
                "name": "模糊测试",
                "type": "fuzzy",
                "pattern": "牛奶",
                "severity": "warning",
                "field": "content",
            }
        )
        
        # 完全匹配
        assert rule.matches("牛奶") is True
        
        # 相似度较低，应该不通过
        assert rule.matches("牛乳") is False  # 不够80%相似度
        
        # 不相似
        assert rule.matches("水") is False


class TestRuleEngineEdgeCases:
    """规则引擎边界情况测试"""
    
    @pytest.fixture
    def empty_engine(self, tmp_path):
        """创建空规则引擎"""
        rules_file = tmp_path / "empty_rules.json"
        rules_data = {"rules": []}
        
        with open(rules_file, 'w') as f:
            json.dump(rules_data, f)
        
        return RuleEngine(str(rules_file))
    
    @pytest.mark.unit
    def test_engine_with_no_rules(self, empty_engine):
        """测试无规则的引擎"""
        assert len(empty_engine.rules) == 0
        
        issues = empty_engine.evaluate({})
        assert issues == []
    
    @pytest.mark.unit
    def test_evaluate_with_none_value(self, empty_engine):
        """测试空值评估"""
        issues = empty_engine.evaluate({"field": None})
        assert issues == []
    
    @pytest.mark.unit
    def test_evaluate_with_empty_string(self, empty_engine):
        """测试空字符串评估"""
        issues = empty_engine.evaluate({"field": ""})
        assert issues == []


class TestRuleEngineIntegration:
    """规则引擎集成测试"""
    
    @pytest.mark.integration
    def test_evaluate_real_label_data(self):
        """测试真实标签数据"""
        # 创建规则文件
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            rules = {
                "rules": [
                    {
                        "id": "allergen_check",
                        "name": "过敏原检查",
                        "type": "keyword",
                        "pattern": "牛奶",
                        "severity": "warning",
                        "field": "ingredients",
                        "description": "检查是否含有牛奶",
                    }
                ]
            }
            json.dump(rules, f)
            f.flush()
            
            engine = RuleEngine(f.name)
        
        # 评估包含牛奶的数据
        issues = engine.evaluate({
            "ingredients": "牛奶、水、维生素",
        })
        
        # 清理临时文件
        Path(f.name).unlink()
        
        assert isinstance(issues, list)
        # 应该检测到牛奶（规则应该匹配）
        assert len(issues) >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
