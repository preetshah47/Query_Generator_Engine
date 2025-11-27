from typing import List, Dict, Any


class JoinPlannerError(Exception):
    pass


class JoinPlanner:
    def __init__(self):
        # Track joins to avoid duplicates
        self._existing_joins = set()

    def plan(self, base_table: str, parsed_fields: List[List[str]], metadata_resolver) -> List[Dict[str, Any]]:
        """
        Generate LEFT JOIN plan for parsed fields
        """
        join_plan: List[Dict[str, Any]] = []

        # Helper to create a unique join key for duplicates
        def join_key(from_table, to_table, fk_field):
            return f"{from_table}->{to_table}.{fk_field}"

        for path in parsed_fields:
            current_table = base_table.lower()

            for i, segment in enumerate(path):
                # Fetch current table metadata
                table_meta = metadata_resolver.resolve_table(current_table)
                columns = table_meta.get("columns", {})
                foreign_keys = table_meta.get("foreign_keys", {})

                # Only follow FK segments (not the last column)
                if segment in foreign_keys:
                    ref_table = foreign_keys[segment]["references"]
                    pk_field = foreign_keys[segment]["field"]

                    key = join_key(current_table, ref_table, segment)
                    if key not in self._existing_joins:
                        join_info = {
                            "join_type": "LEFT JOIN",
                            "from_table": current_table,
                            "to_table": ref_table,
                            "fk_field": segment,
                            "pk_field": pk_field,
                            "on": f"{current_table}.{segment} = {ref_table}.{pk_field}"
                        }
                        join_plan.append(join_info)
                        self._existing_joins.add(key)

                    # Move to next table for nested FK
                    current_table = ref_table
                else:
                    # Segment is a column, not FK → stop traversing
                    break

        return join_plan