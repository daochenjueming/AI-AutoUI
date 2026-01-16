"""FastAPI main application"""

from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import asyncio
from datetime import datetime
from typing import Optional, List

from app.config import settings
from app.models import (
    HealthResponse,
    OCRRequest,
    OCRResponse,
    ExtractionRequest,
    ExtractionResponse,
    LLMCallRequest,
    LLMCallResponse,
    ActivationRequest,
    ActivationResponse,
)
from utils.logger import logger
from services.rule_engine import RuleEngine
from services.llm.base import BaseLLMProvider
from services.llm.openai_adapter import OpenAIAdapter
from services.llm.ollama_adapter import OllamaAdapter
from services.llm.azure_adapter import AzureAdapter
from services.llm.baidu_adapter import BaiduAdapter
from services.ocr_service import get_ocr_service
from services.field_extractor import get_field_extractor
from services.auth_service import get_activation_service
from services.database import get_database_service

# Initialize FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

# Add CORS middleware to allow Electron frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:*", "localhost:*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
rule_engine: Optional[RuleEngine] = None
llm_providers: dict[str, BaseLLMProvider] = {}


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global rule_engine, llm_providers

    logger.info(f"Starting {settings.app_name} v{settings.app_version}")

    # Initialize rule engine
    try:
        rule_engine = RuleEngine(settings.rules_config_path)
        logger.info("Rule engine initialized")
    except Exception as e:
        logger.error(f"Failed to initialize rule engine: {e}")

    # Initialize LLM providers (can be extended based on config)
    try:
        # This is a basic example; in production, load from llm_config.json
        llm_config = {
            "openai": {
                "type": "openai",
                "name": "OpenAI",
                "base_url": "https://api.openai.com/v1",
                "model": "gpt-4o",
                "timeout_seconds": 30,
            },
            "ollama": {
                "type": "local_http",
                "name": "Ollama",
                "base_url": "http://127.0.0.1:11434",
                "model": "qwen2:7b",
                "timeout_seconds": 60,
            },
        }

        # Initialize adapters
        llm_providers["openai"] = OpenAIAdapter(
            "openai", "gpt-4o", llm_config["openai"]
        )
        llm_providers["ollama"] = OllamaAdapter(
            "ollama", "qwen2:7b", llm_config["ollama"]
        )

        logger.info(f"Initialized {len(llm_providers)} LLM providers")
    except Exception as e:
        logger.warning(f"Some LLM providers may not be available: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info(f"Shutting down {settings.app_name}")


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint

    Returns application status and available services
    """
    services = {
        "rule_engine": "ready" if rule_engine else "unavailable",
        "llm_providers": f"{len(llm_providers)} available",
    }

    return HealthResponse(
        status="healthy",
        version=settings.app_version,
        timestamp=datetime.now(),
        services=services,
    )


@app.get("/api/version")
async def get_version():
    """Get application version"""
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "backend_host": settings.backend_host,
        "backend_port": settings.backend_port,
    }


@app.get("/api/rules/stats")
async def get_rules_stats():
    """Get statistics about loaded rules"""
    if not rule_engine:
        raise HTTPException(status_code=503, detail="Rule engine not available")

    return rule_engine.get_rule_stats()


@app.post("/api/rules/reload")
async def reload_rules():
    """Reload rules from configuration file (hot-loading)"""
    if not rule_engine:
        raise HTTPException(status_code=503, detail="Rule engine not available")

    success = rule_engine.reload_rules()
    return {
        "success": success,
        "message": "Rules reloaded successfully" if success else "Failed to reload rules",
    }


@app.get("/api/llm/providers")
async def list_llm_providers():
    """List available LLM providers"""
    return {
        "providers": list(llm_providers.keys()),
        "count": len(llm_providers),
    }


@app.post("/api/llm/test")
async def test_llm_provider(provider: str):
    """
    Test connection to an LLM provider

    Args:
        provider: Provider name

    Returns:
        Connection test result
    """
    if provider not in llm_providers:
        raise HTTPException(status_code=404, detail=f"Provider '{provider}' not found")

    try:
        llm = llm_providers[provider]
        success = await llm.test_connection()
        return {
            "provider": provider,
            "success": success,
            "message": "Connection successful" if success else "Connection failed",
        }
    except Exception as e:
        logger.error(f"LLM test error: {e}")
        return {
            "provider": provider,
            "success": False,
            "message": str(e),
        }


@app.post("/api/llm/call", response_model=LLMCallResponse)
async def call_llm(request: LLMCallRequest):
    """
    Call LLM for text generation

    Args:
        request: LLM call request

    Returns:
        LLM response
    """
    provider_name = request.provider or "ollama"

    if provider_name not in llm_providers:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_name}' not found")

    try:
        llm = llm_providers[provider_name]
        response = await llm.call(
            prompt=request.prompt,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )

        return LLMCallResponse(
            result=response.text,
            provider=llm.name,
            model=llm.model,
            usage=response.usage.dict() if response.usage else None,
            processing_time_ms=response.processing_time_ms,
        )

    except Exception as e:
        logger.error(f"LLM call error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/extraction/evaluate")
async def evaluate_fields(request: ExtractionRequest):
    """
    Evaluate extracted fields against compliance rules

    Args:
        request: Extraction request with OCR results

    Returns:
        Extracted fields and detected issues
    """
    if not rule_engine:
        raise HTTPException(status_code=503, detail="Rule engine not available")

    try:
        # Convert OCR results to field dictionary (simplified version)
        extracted_fields = {
            "ocr_results": [r.dict() for r in request.ocr_results]
        }

        # Evaluate against rules
        issues = rule_engine.evaluate(extracted_fields)

        return {
            "fields": extracted_fields,
            "issues": [issue.dict() for issue in issues],
            "issue_count": len(issues),
        }

    except Exception as e:
        logger.error(f"Evaluation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/ocr", response_model=OCRResponse)
async def perform_ocr(request: OCRRequest):
    """
    Perform OCR on image file

    Args:
        request: OCR request with image path

    Returns:
        OCR results
    """
    try:
        ocr_service = get_ocr_service(
            use_gpu=request.use_gpu,
            lang=request.language or "ch",
        )

        ocr_results = await ocr_service.ocr_image(
            image_path=request.image_path,
            preprocess=request.preprocess,
        )

        if ocr_results is None:
            raise HTTPException(status_code=400, detail="Failed to process image")

        # Get image info
        image_info = ocr_service.get_image_info(request.image_path)

        return OCRResponse(
            success=True,
            image_path=request.image_path,
            ocr_results=ocr_results,
            result_count=len(ocr_results),
            image_info=image_info,
            processing_time_ms=0,  # Could be tracked in OCR service
        )

    except Exception as e:
        logger.error(f"OCR error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/extract")
async def extract_fields(request: ExtractionRequest):
    """
    Extract structured fields from OCR results

    Args:
        request: Extraction request with OCR results

    Returns:
        Extracted fields
    """
    try:
        if not request.ocr_results:
            raise HTTPException(status_code=400, detail="OCR results are required")

        field_extractor = get_field_extractor()
        extracted_fields = await field_extractor.extract_fields(request.ocr_results)

        return ExtractionResponse(
            success=True,
            extracted_fields=extracted_fields,
            ocr_result_count=len(request.ocr_results),
        )

    except Exception as e:
        logger.error(f"Field extraction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/extract-fields")
async def extract_fields_alias(request: ExtractionRequest):
    """
    别名端点：提取结构化字段
    与 /api/extract 功能相同，用于前端兼容性

    Args:
        request: Extraction request with OCR results

    Returns:
        Extracted fields
    """
    return await extract_fields(request)


@app.post("/api/check-compliance")
async def check_compliance(request: dict):
    """
    检查字段合规性

    Args:
        request: 包含提取字段的字典

    Returns:
        合规检查结果和问题列表
    """
    if not rule_engine:
        raise HTTPException(status_code=503, detail="Rule engine not available")

    try:
        # 评估字段
        issues = rule_engine.evaluate(request)

        return {
            "success": True,
            "fields": request,
            "issues": [issue.dict() if hasattr(issue, 'dict') else issue for issue in issues],
            "issue_count": len(issues),
            "compliance_status": "compliant" if len(issues) == 0 else "non_compliant",
        }

    except Exception as e:
        logger.error(f"Compliance check error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# 存储处理结果（生产环境应使用数据库或缓存）
_process_results = {}


@app.post("/api/process-label")
async def process_label(file: UploadFile = File(...)):
    """
    完整处理流程：上传图片 -> OCR -> 字段提取 -> 合规检查

    Args:
        file: 上传的图片文件

    Returns:
        完整的处理结果，包含 OCR、提取字段、合规检查
    """
    import uuid
    import shutil
    import tempfile

    task_id = str(uuid.uuid4())[:8]

    try:
        logger.info(f"处理标签: {file.filename} (task_id: {task_id})")

        # 保存临时文件
        temp_dir = tempfile.gettempdir()
        temp_path = f"{temp_dir}/{task_id}_{file.filename}"

        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Step 1: OCR
        ocr_service = get_ocr_service(use_gpu=False, lang="ch")
        ocr_results = await ocr_service.ocr_image(image_path=temp_path, preprocess=True)

        if ocr_results is None:
            raise HTTPException(status_code=400, detail="OCR 识别失败")

        # Step 2: 字段提取
        field_extractor = get_field_extractor()
        extracted_fields = await field_extractor.extract_fields(ocr_results)

        # Step 3: 合规检查
        issues = []
        if rule_engine:
            fields_dict = {
                "product_name": (
                    extracted_fields.product_name.value
                    if extracted_fields.product_name
                    else ""
                ),
                "ingredients": extracted_fields.ingredients or [],
                "allergens": extracted_fields.allergens or [],
                "net_content": (
                    extracted_fields.net_content.value
                    if extracted_fields.net_content
                    else ""
                ),
                "production_date": (
                    extracted_fields.production_date.value
                    if extracted_fields.production_date
                    else ""
                ),
                "expiration_date": (
                    extracted_fields.expiration_date.value
                    if extracted_fields.expiration_date
                    else ""
                ),
            }
            issues = rule_engine.evaluate(fields_dict)

        result = {
            "task_id": task_id,
            "success": True,
            "filename": file.filename,
            "ocr_results": [
                {
                    "text": text,
                    "confidence": confidence,
                    "bbox": bbox,
                }
                for text, confidence, bbox in ocr_results
            ],
            "extracted_fields": extracted_fields.dict() if hasattr(extracted_fields, "dict") else extracted_fields,
            "issues": [issue.dict() if hasattr(issue, "dict") else issue for issue in issues],
            "issue_count": len(issues),
            "compliance_status": "compliant" if len(issues) == 0 else "non_compliant",
            "timestamp": datetime.now().isoformat(),
        }

        # 保存结果到内存
        _process_results[task_id] = result

        logger.info(f"处理完成: {task_id}, 问题数: {len(issues)}")

        return result

    except Exception as e:
        logger.error(f"标签处理错误 ({task_id}): {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # 清理临时文件
        try:
            import os

            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception as e:
            logger.warning(f"无法删除临时文件: {e}")


@app.get("/api/process-result/{task_id}")
async def get_process_result(task_id: str):
    """
    获取处理结果

    Args:
        task_id: 任务 ID

    Returns:
        之前保存的处理结果
    """
    if task_id not in _process_results:
        raise HTTPException(status_code=404, detail=f"任务 {task_id} 未找到")

    return _process_results[task_id]


@app.post("/api/process-complete")
async def process_complete(request: OCRRequest):
    """
    Complete pipeline: OCR -> Extract -> Evaluate

    Args:
        request: Image file path

    Returns:
        Full processing results including compliance issues
    """
    try:
        # Step 1: OCR
        ocr_service = get_ocr_service(
            use_gpu=request.use_gpu,
            lang=request.language or "ch",
        )

        ocr_results = await ocr_service.ocr_image(
            image_path=request.image_path,
            preprocess=request.preprocess,
        )

        if ocr_results is None:
            raise HTTPException(status_code=400, detail="Failed to process image")

        # Step 2: Extract fields
        field_extractor = get_field_extractor()
        extracted_fields = await field_extractor.extract_fields(ocr_results)

        # Step 3: Evaluate against rules
        issues = []
        if rule_engine:
            # Convert extracted fields to dict for rule evaluation
            fields_dict = {
                "product_name": (
                    extracted_fields.product_name.value
                    if extracted_fields.product_name
                    else ""
                ),
                "ingredients": extracted_fields.ingredients or [],
                "allergens": extracted_fields.allergens or [],
                "net_content": (
                    extracted_fields.net_content.value
                    if extracted_fields.net_content
                    else ""
                ),
                "production_date": (
                    extracted_fields.production_date.value
                    if extracted_fields.production_date
                    else ""
                ),
                "expiration_date": (
                    extracted_fields.expiration_date.value
                    if extracted_fields.expiration_date
                    else ""
                ),
            }
            issues = rule_engine.evaluate(fields_dict)

        return {
            "success": True,
            "image_path": request.image_path,
            "ocr_result_count": len(ocr_results),
            "extracted_fields": extracted_fields.dict(),
            "compliance_issues": [issue.dict() for issue in issues],
            "issue_count": len(issues),
            "issue_severity_summary": {
                "critical": len([i for i in issues if i.severity == "critical"]),
                "warning": len([i for i in issues if i.severity == "warning"]),
                "info": len([i for i in issues if i.severity == "info"]),
            },
        }

    except Exception as e:
        logger.error(f"Complete processing error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/activate")
async def activate_application(request: ActivationRequest):
    """
    Activate the application with activation code

    Args:
        request: Activation code request

    Returns:
        Activation result
    """
    # TODO: Implement actual activation logic
    # This is a placeholder for the activation system

    if not request.activation_code:
        raise HTTPException(status_code=400, detail="Activation code is required")

    # Placeholder validation
    if len(request.activation_code) < 10:
        return ActivationResponse(
            success=False,
            message="Invalid activation code format",
        )

    logger.info(f"Application activated with code: {request.activation_code[:5]}...")

    return ActivationResponse(
        success=True,
        message="Application activated successfully",
        expires_at=None,  # No expiration in this version
    )


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/api/health",
    }


@app.get("/api/stats")
async def get_statistics():
    """
    Get application statistics

    Returns statistics about processing, issues, etc.
    """
    try:
        db = get_database_service()
        stats = db.get_statistics()
        return {
            "success": True,
            "statistics": stats,
        }
    except Exception as e:
        logger.error(f"Failed to get statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/audit-logs")
async def get_audit_logs(
    action: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
):
    """
    Get audit logs

    Args:
        action: Filter by action type
        limit: Maximum records to return
        offset: Skip first N records

    Returns:
        List of audit logs
    """
    try:
        db = get_database_service()
        logs = db.get_audit_logs(action=action, limit=limit, offset=offset)
        return {
            "success": True,
            "count": len(logs),
            "logs": [
                {
                    "id": log.id,
                    "timestamp": log.timestamp.isoformat(),
                    "action": log.action,
                    "image_path": log.image_path,
                    "issue_count": log.issue_count,
                    "critical_count": log.critical_count,
                    "warning_count": log.warning_count,
                    "processing_time_ms": log.processing_time_ms,
                }
                for log in logs
            ],
        }
    except Exception as e:
        logger.error(f"Failed to get audit logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/activation/status")
async def get_activation_status():
    """
    Get application activation status

    Returns:
        Activation status information
    """
    try:
        auth_service = get_activation_service()
        status = auth_service.get_activation_status()
        return {
            "success": True,
            "status": status,
        }
    except Exception as e:
        logger.error(f"Failed to get activation status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/activation/activate")
async def activate_app(request: ActivationRequest):
    """
    Activate application with code

    Args:
        request: Activation request with code

    Returns:
        Activation result
    """
    if not request.activation_code:
        raise HTTPException(status_code=400, detail="Activation code is required")

    try:
        auth_service = get_activation_service()
        
        # In production, validate against a real activation service
        # For now, accept any code with valid format
        if len(request.activation_code) < 10:
            raise HTTPException(
                status_code=400,
                detail="Invalid activation code format",
            )

        # Save activation (simplified - in production, use proper validation)
        success = auth_service.activate_application(
            activation_code=request.activation_code,
            license_key="demo-key",  # Use actual license key in production
            duration_days=365,
        )

        if success:
            logger.info("Application activated successfully")
            return ActivationResponse(
                success=True,
                message="Application activated successfully",
                expires_at=None,
            )
        else:
            raise HTTPException(status_code=400, detail="Activation failed")

    except Exception as e:
        logger.error(f"Activation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    logger.error(f"HTTP error {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "status_code": exc.status_code,
            "detail": exc.detail,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "status_code": 500,
            "detail": "Internal server error",
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.backend_host,
        port=settings.backend_port,
        log_level=settings.log_level.lower(),
    )
