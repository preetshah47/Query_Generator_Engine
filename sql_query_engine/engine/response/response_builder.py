from typing import Any, Dict


class ResponseBuilder:
    """
    Utility for generating standardized success and error responses.
    """
    @staticmethod
    def success(payload: Any) -> Dict[str, Any]:
        return {"status": "success", "data": payload}

    @staticmethod
    def error(message: str, code: int = 400) -> Dict[str, Any]:
        return {"status": "error", "message": message, "code": code}
