from app.libs.mekanix_timestamps_v1.logutil import get_logger

logger = get_logger()
logger.info("hello", extra={"request_id": "abc", "api_key": "SENSITIVE"})
