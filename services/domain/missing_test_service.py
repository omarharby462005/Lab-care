import logging
from dataclasses import dataclass
from typing import Optional
from models.models import AnalysisNotFound, db

logger = logging.getLogger(__name__)

@dataclass
class LogMissingTestResult:
    success: bool
    message: Optional[str] = None

class MissingTestService:
    @staticmethod
    def log_missing_test(test_name: str, phone_number: str = None, patient_name: str = None) -> LogMissingTestResult:
        """Log an unlisted test requested by a patient (prevent duplicates)."""
        try:
            name_clean = test_name.strip()
            # فحص إذا كان التحليل مسجل مسبقاً بنفس الاسم (ورقم الهاتف إن وجد)
            existing = AnalysisNotFound.query.filter(
                AnalysisNotFound.test_name.ilike(name_clean)
            )
            if phone_number:
                existing = existing.filter(AnalysisNotFound.phone_number == phone_number.strip())
            
            if existing.first():
                # موجود بالفعل - نتجاهل التكرار في صمت
                return LogMissingTestResult(success=True, message="Already logged.")

            record = AnalysisNotFound(
                test_name=name_clean,
                patient_name=patient_name.strip() if patient_name else None,
                phone_number=phone_number.strip() if phone_number else None,
            )
            db.session.add(record)
            db.session.commit()
            return LogMissingTestResult(success=True, message="Missing test logged successfully.")
        except Exception as e:
            db.session.rollback()
            logger.exception("Failed to log missing test: %s", e)
            return LogMissingTestResult(success=False, message="Error logging missing test.")

    @staticmethod
    def delete_missing_test(test_id: int):
        """حذف تحليل من قائمة التحاليل غير المسجلة."""
        record = db.session.get(AnalysisNotFound, test_id)
        if not record:
            return False, "التحليل غير موجود"
        try:
            db.session.delete(record)
            db.session.commit()
            return True, "تم حذف التحليل بنجاح"
        except Exception as e:
            db.session.rollback()
            logger.exception("Error deleting missing test: %s", e)
            return False, "حدث خطأ أثناء الحذف"
            
    @staticmethod
    def get_all_missing_tests(page=1, per_page=15, search=None):
        query = AnalysisNotFound.query
        if search:
            query = query.filter(
                db.or_(
                    AnalysisNotFound.test_name.ilike(f'%{search}%'),
                    AnalysisNotFound.phone_number.ilike(f'%{search}%'),
                    AnalysisNotFound.patient_name.ilike(f'%{search}%'),
                )
            )
        return query.order_by(AnalysisNotFound.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)