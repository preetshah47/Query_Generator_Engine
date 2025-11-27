from typing import List, Dict, Any
from common.types import SelectExpr, JoinPlan


class SQLBuilderError(Exception):
    pass


class SQLBuilder:
    def __init__(self):
        pass

    def build_select_list(
        self,
        base_table: str,
        parsed_fields: List[List[str]],
        join_plan: JoinPlan
    ) -> List[SelectExpr]:
        """
        Build a list of fully qualified SELECT expressions with aliases.
        """
        # Map for resolving foreign key segment to target table
        fk_to_table = {}
        for join in join_plan:
            fk_to_table[(join["from_table"], join["fk_field"])] = join["to_table"]

        select_list = []
        seen_columns = set()

        for path in parsed_fields:
            current_table = base_table.lower()
            for i, segment in enumerate(path):
                # If segment is FK, move to target table
                if (current_table, segment) in fk_to_table:
                    current_table = fk_to_table[(current_table, segment)]
                else:
                    # Last segment = column
                    column = segment
                    alias = "_".join(path)  # e.g., partner_id_name
                    expr = f"{current_table}.{column} AS {alias}"
                    if expr not in seen_columns:
                        select_list.append(expr)
                        seen_columns.add(expr)
                    break  # stop after hitting column

        return select_list

    def build(self, base_table: str, parsed_fields: List[List[str]], join_plan: JoinPlan) -> str:
        """
        Build a minimal SQL query using the SELECT list and join plan.
        """
        select_list = self.build_select_list(base_table, parsed_fields, join_plan)
        select_sql = ",\n    ".join(select_list)
        from_clause = f"FROM {base_table}"

        # Include JOINs
        join_clauses = []
        for join in join_plan:
            join_clauses.append(
                f'{join["join_type"]} {join["to_table"]} ON {join["on"]}'
            )

        sql = f"SELECT\n    {select_sql}\n{from_clause}"
        if join_clauses:
            sql += "\n" + "\n".join(join_clauses)
        sql += ";"
        return sql