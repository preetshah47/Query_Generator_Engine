from typing import List, Optional
import re

from common.exceptions import ValidationError
from common.utils import normalize_table_name
from engine.metadata.resolver import MetadataResolver

# Regex to check valid identifiers (alphabetic + underscore, no numbers)
VALID_IDENTIFIER_REGEX = re.compile(r"^[a-zA-Z_]+$")


class RequestValidator:
    def __init__(self):
        pass

    def validate(
        self, 
        base_table: str, 
        fields: List[str], 
        metadata_resolver: Optional[MetadataResolver] = None
    ) -> List[str]:
        """
        Validate request structure:
        1. base_table is non-empty string and valid identifier
        2. fields is non-empty list of strings
        3. each field path has valid segments (dot-separated identifiers)
        4. validate against table metadata if metadata_resolver is provided
        Returns normalized fields list (all lowercase)
        Raises ValidationError on failure
        """
        # --- Validate base table ---
        if not base_table or not isinstance(base_table, str):
            raise ValidationError("base_table must be a non-empty string.")
        base_table = normalize_table_name(base_table)
        if not VALID_IDENTIFIER_REGEX.match(base_table):
            raise ValidationError(f"base_table '{base_table}' is invalid. Only alphabetic characters + underscores allowed.")

        # --- Validate fields list ---
        if not fields or not isinstance(fields, list):
            raise ValidationError("fields must be a non-empty list of strings.")

        normalized_fields = []

        for field_path in fields:
            if not field_path or not isinstance(field_path, str):
                raise ValidationError(f"Field path '{field_path}' must be a non-empty string.")

            segments = [seg.strip() for seg in field_path.split(".")]

            if any(seg == "" for seg in segments):
                raise ValidationError(f"Field path '{field_path}' is invalid: contains empty segment(s).")

            # Validate each segment
            for seg in segments:
                if not VALID_IDENTIFIER_REGEX.match(seg):
                    raise ValidationError(
                        f"Segment '{seg}' in field path '{field_path}' is invalid. Only alphabetic characters + underscores allowed."
                    )

            # --- Metadata-aware validation ---
            if metadata_resolver:
                current_table = base_table
                for i, seg in enumerate(segments):
                    table_meta = metadata_resolver.resolve_table(current_table)
                    columns = table_meta.get("columns", {})
                    foreign_keys = table_meta.get("foreign_keys", {})

                    # Invalid column
                    if seg not in columns:
                        raise ValidationError(
                            f"Field path '{field_path}' invalid: column '{seg}' does not exist in table '{current_table}'."
                        )

                    is_last = (i == len(segments) - 1)

                    # NOT LAST SEGMENT → must be FK
                    if not is_last:
                        if seg not in foreign_keys:
                            raise ValidationError(
                                f"Field path '{field_path}' invalid: '{seg}' is not a relation."
                            )
                        current_table = foreign_keys[seg]["references"]
                        continue

                    # LAST SEGMENT → cannot be a relational field
                    if is_last and seg in foreign_keys:
                        raise ValidationError(
                            f"Relational field '{field_path}' must include at least one sub-field "
                            f"(e.g., '{field_path}.name')."
                        )


            # Normalize each segment
            normalized_fields.append(".".join([s.lower() for s in segments]))

        return normalized_fields