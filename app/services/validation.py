import json
import re
from typing import Dict, List, Any, Tuple
from datetime import datetime
from app.models.contract import Contract


class ContractValidator:
    def __init__(self, contract: Contract):
        self.contract = contract
        self.errors = []

    def validate_format(self, submitted_data: Dict) -> Tuple[bool, List[str]]:
        errors = []
        required_fields = self.contract.required_fields or []

        for field in required_fields:
            if field not in submitted_data:
                errors.append(f"Missing required field: {field}")
            elif not submitted_data[field]:
                errors.append(f"Empty required field: {field}")

        if self.contract.template_format == "JSON":
            try:
                json.dumps(submitted_data)
            except (TypeError, ValueError):
                errors.append("Invalid JSON format")

        return len(errors) == 0, errors

    def validate_content(self, submitted_data: Dict) -> Dict:
        validated_data = {}
        guidelines = self.contract.guidelines or {}

        for field, rules in guidelines.items():
            if field in submitted_data:
                value = submitted_data[field]
                validated_value, field_errors = self._validate_field(field, value, rules)

                if validated_value is not None:
                    validated_data[field] = validated_value
                if field_errors:
                    self.errors.extend(field_errors)

        return validated_data

    def _validate_field(self, field: str, value: Any, rules: Dict) -> Tuple[Any, List[str]]:
        errors = []

        if "type" in rules:
            expected_type = rules["type"]
            if expected_type == "number":
                try:
                    value = float(value)
                except ValueError:
                    errors.append(f"Field '{field}' must be a number")
            elif expected_type == "integer":
                try:
                    value = int(value)
                except ValueError:
                    errors.append(f"Field '{field}' must be an integer")
            elif expected_type == "date":
                try:
                    value = datetime.strptime(value, "%Y-%m-%d")
                except ValueError:
                    errors.append(f"Field '{field}' must be a date in YYYY-MM-DD format")

        if "min" in rules and isinstance(value, (int, float)):
            if value < rules["min"]:
                errors.append(f"Field '{field}' must be at least {rules['min']}")

        if "max" in rules and isinstance(value, (int, float)):
            if value > rules["max"]:
                errors.append(f"Field '{field}' must be at most {rules['max']}")

        if "pattern" in rules and isinstance(value, str):
            if not re.match(rules["pattern"], value):
                errors.append(f"Field '{field}' does not match required pattern")

        return value, errors

    def extract_proposal_details(self, validated_data: Dict) -> Dict:
        details = {
            "proposed_timeline_days": validated_data.get("timeline_days"),
            "total_cost": validated_data.get("total_cost"),
            "guarantee_period_months": validated_data.get("guarantee_months"),
            "features_offered": validated_data.get("features", [])
        }

        for key in ["proposed_timeline_days", "guarantee_period_months"]:
            if details[key]:
                try:
                    details[key] = int(details[key])
                except (ValueError, TypeError):
                    details[key] = None

        if details["total_cost"]:
            try:
                details["total_cost"] = float(details["total_cost"])
            except (ValueError, TypeError):
                details["total_cost"] = None

        return details