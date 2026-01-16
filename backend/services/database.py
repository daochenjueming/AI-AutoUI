"""Database service and models"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from app.config import settings
from utils.logger import logger

# Create database base
Base = declarative_base()


class AuditLog(Base):
    """Audit log record model"""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    action = Column(String(100), index=True)  # e.g., "ocr", "extract", "evaluate"
    image_path = Column(String(500))
    result_summary = Column(Text)  # JSON string with results
    issue_count = Column(Integer, default=0)
    critical_count = Column(Integer, default=0)
    warning_count = Column(Integer, default=0)
    processing_time_ms = Column(Float, default=0.0)
    user_id = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)


class ProcessingResult(Base):
    """Detailed processing result record"""
    __tablename__ = "processing_results"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    image_path = Column(String(500), index=True)
    
    # OCR Data
    ocr_result_count = Column(Integer, default=0)
    ocr_json = Column(Text)  # Store OCR results as JSON
    
    # Extracted Fields
    extracted_fields_json = Column(Text)  # Store extracted fields as JSON
    
    # Compliance Issues
    issues_json = Column(Text)  # Store compliance issues as JSON
    total_issues = Column(Integer, default=0)
    
    # Metadata
    processing_duration_ms = Column(Float, default=0.0)
    model_used = Column(String(100), nullable=True)
    llm_provider = Column(String(100), nullable=True)


class DatabaseService:
    """Service for database operations"""

    def __init__(self):
        """Initialize database service"""
        # Ensure data directory exists
        settings.data_dir.mkdir(parents=True, exist_ok=True)

        # Database URL
        db_url = settings.database_url
        
        # Replace sqlite:/// with absolute path
        if db_url.startswith("sqlite:///"):
            db_path = settings.data_dir / "audit.db"
            db_url = f"sqlite:///{db_path}"

        logger.info(f"Initializing database: {db_url}")

        self.engine = create_engine(
            db_url,
            echo=settings.database_echo,
            connect_args={"check_same_thread": False} if "sqlite" in db_url else {}
        )

        # Create tables
        Base.metadata.create_all(bind=self.engine)
        logger.info("Database tables created")

        # Create session factory
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )

    def get_session(self) -> Session:
        """
        Get database session

        Returns:
            Database session
        """
        return self.SessionLocal()

    def add_audit_log(
        self,
        action: str,
        image_path: str,
        result_summary: str,
        issue_count: int = 0,
        critical_count: int = 0,
        warning_count: int = 0,
        processing_time_ms: float = 0.0,
        user_id: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> Optional[int]:
        """
        Add audit log entry

        Args:
            action: Action type
            image_path: Image file path
            result_summary: JSON result summary
            issue_count: Total issues found
            critical_count: Critical issues count
            warning_count: Warning issues count
            processing_time_ms: Processing duration
            user_id: User ID (optional)
            notes: Additional notes (optional)

        Returns:
            Log ID or None if failed
        """
        try:
            session = self.get_session()
            log = AuditLog(
                action=action,
                image_path=image_path,
                result_summary=result_summary,
                issue_count=issue_count,
                critical_count=critical_count,
                warning_count=warning_count,
                processing_time_ms=processing_time_ms,
                user_id=user_id,
                notes=notes,
            )
            session.add(log)
            session.commit()
            log_id = log.id
            session.close()
            logger.info(f"Audit log added: {log_id}")
            return log_id
        except Exception as e:
            logger.error(f"Failed to add audit log: {e}")
            return None

    def add_processing_result(
        self,
        image_path: str,
        ocr_result_count: int,
        ocr_json: str,
        extracted_fields_json: str,
        issues_json: str,
        total_issues: int,
        processing_duration_ms: float = 0.0,
        model_used: Optional[str] = None,
        llm_provider: Optional[str] = None,
    ) -> Optional[int]:
        """
        Add detailed processing result

        Args:
            image_path: Image file path
            ocr_result_count: Number of OCR results
            ocr_json: OCR results as JSON
            extracted_fields_json: Extracted fields as JSON
            issues_json: Compliance issues as JSON
            total_issues: Total issues count
            processing_duration_ms: Processing time
            model_used: OCR model name
            llm_provider: LLM provider name

        Returns:
            Result ID or None if failed
        """
        try:
            session = self.get_session()
            result = ProcessingResult(
                image_path=image_path,
                ocr_result_count=ocr_result_count,
                ocr_json=ocr_json,
                extracted_fields_json=extracted_fields_json,
                issues_json=issues_json,
                total_issues=total_issues,
                processing_duration_ms=processing_duration_ms,
                model_used=model_used,
                llm_provider=llm_provider,
            )
            session.add(result)
            session.commit()
            result_id = result.id
            session.close()
            logger.info(f"Processing result added: {result_id}")
            return result_id
        except Exception as e:
            logger.error(f"Failed to add processing result: {e}")
            return None

    def get_audit_logs(
        self,
        action: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[AuditLog]:
        """
        Get audit logs with optional filtering

        Args:
            action: Filter by action type
            limit: Maximum records to return
            offset: Skip first N records

        Returns:
            List of audit logs
        """
        try:
            session = self.get_session()
            query = session.query(AuditLog)

            if action:
                query = query.filter(AuditLog.action == action)

            logs = query.order_by(AuditLog.timestamp.desc()).limit(limit).offset(offset).all()
            session.close()
            return logs
        except Exception as e:
            logger.error(f"Failed to query audit logs: {e}")
            return []

    def get_processing_results(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> List[ProcessingResult]:
        """
        Get processing results

        Args:
            limit: Maximum records to return
            offset: Skip first N records

        Returns:
            List of processing results
        """
        try:
            session = self.get_session()
            results = session.query(ProcessingResult)\
                .order_by(ProcessingResult.timestamp.desc())\
                .limit(limit)\
                .offset(offset)\
                .all()
            session.close()
            return results
        except Exception as e:
            logger.error(f"Failed to query processing results: {e}")
            return []

    def get_statistics(self) -> dict:
        """
        Get database statistics

        Returns:
            Statistics dictionary
        """
        try:
            session = self.get_session()

            # Get counts
            total_audits = session.query(AuditLog).count()
            total_results = session.query(ProcessingResult).count()

            # Get issue summary
            ocr_logs = session.query(AuditLog).filter(AuditLog.action == "ocr").count()
            extract_logs = session.query(AuditLog).filter(AuditLog.action == "extract").count()
            evaluate_logs = session.query(AuditLog).filter(AuditLog.action == "evaluate").count()

            # Calculate averages
            avg_issues = 0
            avg_processing_time = 0.0

            if total_audits > 0:
                avg_issues = session.query(AuditLog).with_entities(
                    (AuditLog.issue_count)
                ).scalar()
                avg_processing_time = session.query(AuditLog).with_entities(
                    (AuditLog.processing_time_ms)
                ).scalar() or 0.0

            session.close()

            return {
                "total_audits": total_audits,
                "total_results": total_results,
                "ocr_count": ocr_logs,
                "extract_count": extract_logs,
                "evaluate_count": evaluate_logs,
                "avg_issues_per_image": avg_issues,
                "avg_processing_time_ms": avg_processing_time,
            }
        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            return {}

    def cleanup_old_records(self, days: int = 30) -> int:
        """
        Delete records older than specified days

        Args:
            days: Delete records older than N days

        Returns:
            Number of deleted records
        """
        try:
            from datetime import timedelta
            
            session = self.get_session()
            cutoff_date = datetime.utcnow() - timedelta(days=days)

            # Delete old audit logs
            deleted_logs = session.query(AuditLog).filter(
                AuditLog.timestamp < cutoff_date
            ).delete()

            # Delete old processing results
            deleted_results = session.query(ProcessingResult).filter(
                ProcessingResult.timestamp < cutoff_date
            ).delete()

            session.commit()
            session.close()

            total_deleted = deleted_logs + deleted_results
            logger.info(f"Cleaned up {total_deleted} old records")
            return total_deleted

        except Exception as e:
            logger.error(f"Failed to cleanup old records: {e}")
            return 0


# Global database service instance
_db_service: Optional[DatabaseService] = None


def get_database_service() -> DatabaseService:
    """
    Get or create global database service instance

    Returns:
        DatabaseService instance
    """
    global _db_service

    if _db_service is None:
        _db_service = DatabaseService()

    return _db_service
