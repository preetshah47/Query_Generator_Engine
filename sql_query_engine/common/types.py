"""
Shared type hints and lightweight data classes for POC.
"""

from typing import List, Dict, Any

SelectExpr = str
JoinPlan = List[Dict[str, Any]]
Metadata = Dict[str, Any]
