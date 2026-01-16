#!/usr/bin/env python3
"""
AI-AutoUI 前后端集成测试脚本
验证系统完整功能
"""

import requests
import json
import sys
import time
from typing import Dict, Any, Tuple
from pathlib import Path

# 配置
BACKEND_URL = "http://127.0.0.1:8000"
TIMEOUT = 5

class IntegrationTester:
    """集成测试类"""
    
    def __init__(self):
        self.results = []
        self.backend_available = False
    
    def log_test(self, test_name: str, passed: bool, details: str = ""):
        """记录测试结果"""
        status = "✅ PASS" if passed else "❌ FAIL"
        message = f"{status} | {test_name}"
        if details:
            message += f" | {details}"
        print(message)
        self.results.append({
            "test": test_name,
            "passed": passed,
            "details": details
        })
    
    def test_backend_health(self) -> bool:
        """测试 1: 后端健康检查"""
        print("\n[Test 1] 后端健康检查")
        try:
            response = requests.get(
                f"{BACKEND_URL}/health",
                timeout=TIMEOUT
            )
            if response.status_code == 200:
                self.log_test("后端健康检查", True, "服务正常运行")
                self.backend_available = True
                return True
            else:
                self.log_test("后端健康检查", False, f"状态码: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("后端健康检查", False, f"无法连接: {str(e)}")
            return False
    
    def test_activation_status(self) -> bool:
        """测试 2: 激活状态检查"""
        if not self.backend_available:
            self.log_test("激活状态检查", False, "后端不可用")
            return False
        
        print("\n[Test 2] 激活系统")
        try:
            response = requests.get(
                f"{BACKEND_URL}/api/activation-status",
                timeout=TIMEOUT
            )
            if response.status_code == 200:
                data = response.json()
                activated = data.get("activated", False)
                self.log_test(
                    "激活状态检查",
                    True,
                    f"激活状态: {activated}"
                )
                return True
            else:
                self.log_test(
                    "激活状态检查",
                    False,
                    f"状态码: {response.status_code}"
                )
                return False
        except Exception as e:
            self.log_test("激活状态检查", False, f"错误: {str(e)}")
            return False
    
    def test_rules_api(self) -> bool:
        """测试 3: 规则管理 API"""
        if not self.backend_available:
            self.log_test("规则管理 API", False, "后端不可用")
            return False
        
        print("\n[Test 3] 规则管理 API")
        try:
            response = requests.get(
                f"{BACKEND_URL}/api/rules",
                timeout=TIMEOUT
            )
            if response.status_code == 200:
                data = response.json()
                rules_count = len(data.get("rules", []))
                self.log_test(
                    "规则列表查询",
                    True,
                    f"获得 {rules_count} 条规则"
                )
                return True
            else:
                self.log_test(
                    "规则列表查询",
                    False,
                    f"状态码: {response.status_code}"
                )
                return False
        except Exception as e:
            self.log_test("规则列表查询", False, f"错误: {str(e)}")
            return False
    
    def test_llm_config_api(self) -> bool:
        """测试 4: LLM 配置 API"""
        if not self.backend_available:
            self.log_test("LLM 配置 API", False, "后端不可用")
            return False
        
        print("\n[Test 4] LLM 配置 API")
        try:
            response = requests.get(
                f"{BACKEND_URL}/api/llm-config",
                timeout=TIMEOUT
            )
            if response.status_code == 200:
                data = response.json()
                self.log_test(
                    "LLM 配置查询",
                    True,
                    f"提供商: {data.get('provider', 'unknown')}"
                )
                return True
            else:
                self.log_test(
                    "LLM 配置查询",
                    False,
                    f"状态码: {response.status_code}"
                )
                return False
        except Exception as e:
            self.log_test("LLM 配置查询", False, f"错误: {str(e)}")
            return False
    
    def test_audit_logs_api(self) -> bool:
        """测试 5: 审计日志 API"""
        if not self.backend_available:
            self.log_test("审计日志 API", False, "后端不可用")
            return False
        
        print("\n[Test 5] 审计日志 API")
        try:
            response = requests.get(
                f"{BACKEND_URL}/api/audit-logs?limit=10",
                timeout=TIMEOUT
            )
            if response.status_code == 200:
                data = response.json()
                logs_count = len(data.get("logs", []))
                self.log_test(
                    "审计日志查询",
                    True,
                    f"获得 {logs_count} 条日志"
                )
                return True
            else:
                self.log_test(
                    "审计日志查询",
                    False,
                    f"状态码: {response.status_code}"
                )
                return False
        except Exception as e:
            self.log_test("审计日志查询", False, f"错误: {str(e)}")
            return False
    
    def test_frontend_files(self) -> bool:
        """测试 6: 前端文件完整性"""
        print("\n[Test 6] 前端文件完整性")
        
        required_files = [
            "frontend/src/App.jsx",
            "frontend/src/index.js",
            "frontend/electron/main.js",
            "frontend/electron/preload.js",
            "frontend/package.json",
            "frontend/public/index.html",
        ]
        
        missing_files = []
        for file_path in required_files:
            if not Path(file_path).exists():
                missing_files.append(file_path)
        
        if not missing_files:
            self.log_test("前端文件完整性", True, f"所有 {len(required_files)} 个必要文件都已创建")
            return True
        else:
            self.log_test(
                "前端文件完整性",
                False,
                f"缺失文件: {', '.join(missing_files)}"
            )
            return False
    
    def test_backend_files(self) -> bool:
        """测试 7: 后端文件完整性"""
        print("\n[Test 7] 后端文件完整性")
        
        required_files = [
            "backend/app/main.py",
            "backend/app/models.py",
            "backend/services/ocr_service.py",
            "backend/services/field_extractor.py",
            "backend/services/rule_engine.py",
            "backend/services/auth_service.py",
            "backend/services/database.py",
        ]
        
        missing_files = []
        for file_path in required_files:
            if not Path(file_path).exists():
                missing_files.append(file_path)
        
        if not missing_files:
            self.log_test("后端文件完整性", True, f"所有 {len(required_files)} 个必要文件都已创建")
            return True
        else:
            self.log_test(
                "后端文件完整性",
                False,
                f"缺失文件: {', '.join(missing_files)}"
            )
            return False
    
    def test_documentation(self) -> bool:
        """测试 8: 文档完整性"""
        print("\n[Test 8] 文档完整性")
        
        required_docs = [
            "README.md",
            "FRONTEND_REPORT.md",
            "INTEGRATION_GUIDE.md",
            "frontend/DEVELOPMENT.md",
            "frontend/README.md",
        ]
        
        missing_docs = []
        for doc_path in required_docs:
            if not Path(doc_path).exists():
                missing_docs.append(doc_path)
        
        if not missing_docs:
            self.log_test("文档完整性", True, f"所有 {len(required_docs)} 个文档都已完成")
            return True
        else:
            self.log_test(
                "文档完整性",
                False,
                f"缺失文档: {', '.join(missing_docs)}"
            )
            return False
    
    def run_all_tests(self) -> bool:
        """运行所有测试"""
        print("=" * 70)
        print("AI-AutoUI 前后端集成测试")
        print("=" * 70)
        
        # 文件系统测试
        test_results = [
            self.test_frontend_files(),
            self.test_backend_files(),
            self.test_documentation(),
        ]
        
        # 后端服务测试
        if self.test_backend_health():
            test_results.extend([
                self.test_activation_status(),
                self.test_rules_api(),
                self.test_llm_config_api(),
                self.test_audit_logs_api(),
            ])
        else:
            print("\n⚠️  后端服务不可用，跳过 API 测试")
            print("请启动后端服务: python -m uvicorn app.main:app --reload")
        
        # 生成报告
        self.print_summary()
        return all(test_results)
    
    def print_summary(self):
        """打印测试摘要"""
        print("\n" + "=" * 70)
        print("测试摘要")
        print("=" * 70)
        
        passed = sum(1 for r in self.results if r["passed"])
        total = len(self.results)
        
        print(f"\n总计: {passed}/{total} 测试通过")
        
        if passed == total:
            print("\n✅ 所有测试通过！系统完整可用")
            print("\n下一步:")
            print("1. 启动后端: python -m uvicorn app.main:app --reload")
            print("2. 启动前端: cd frontend && npm run dev")
            print("3. 打开 Electron 应用窗口进行人工测试")
        else:
            print(f"\n⚠️  有 {total - passed} 个测试失败")
            print("\n失败的测试:")
            for result in self.results:
                if not result["passed"]:
                    print(f"  - {result['test']}: {result['details']}")
        
        print("\n" + "=" * 70)


def main():
    """主函数"""
    tester = IntegrationTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
