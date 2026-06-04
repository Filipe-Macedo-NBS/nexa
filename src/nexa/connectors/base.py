from __future__ import annotations

from abc import ABC, abstractmethod

from nexa.contracts.data_result import DataResult
from nexa.contracts.request_plan import RequestPlan


class DataConnector(ABC):
    source: str

    @abstractmethod
    def execute(self, plan: RequestPlan) -> DataResult:
        """Execute a source-specific plan and return a normalized data result."""

