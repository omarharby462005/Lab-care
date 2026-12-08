import logging
from dataclasses import dataclass
from typing import Optional
from langchain_core.tools import tool
from services.domain.missing_test_service import MissingTestService

logger = logging.getLogger(__name__)

@dataclass
class LogMissingTestOutput:
    success: bool
    message: Optional[str] = None

@tool
def log_missing_test_tool(
    test_name: str,
    patient_name: Optional[str] = None,
    phone_number: Optional[str] = None,
) -> LogMissingTestOutput:
    """
    Logs an unlisted or missing laboratory test requested by a patient.
    Call this when a patient asks to book a test not found in our laboratory database.

    Args:
        test_name: Name of the unlisted test requested by the user.
        patient_name: Name of the patient from booking details.
        phone_number: Phone number of the patient from booking details.
    """
    try:
        res = MissingTestService.log_missing_test(
            test_name=test_name,
            patient_name=patient_name,
            phone_number=phone_number,
        )
        return LogMissingTestOutput(success=res.success, message=res.message)
    except Exception as e:
        logger.exception("Error in log_missing_test_tool: %s", e)
        return LogMissingTestOutput(success=False, message=str(e))