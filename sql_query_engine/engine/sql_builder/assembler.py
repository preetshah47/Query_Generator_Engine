from typing import List, Dict
from common.types import SelectExpr, JoinPlan


class SQLAssemblyError(Exception):
    pass


class SQLAssembler:
    def __init__(self):
        pass

    def assemble_sql(
        self,
        base_table: str,
        select_list: List[SelectExpr],
        join_plan: JoinPlan
    ) -> str:
        """
        Build the final SQL query string from the SELECT list and join plan.
        """
        if not select_list:
            raise SQLAssemblyError("SELECT list is empty, cannot build SQL.")

        # --- Step 1: Build SELECT clause ---
        select_clause = ",\n    ".join(select_list)
        sql = f"SELECT\n    {select_clause}\nFROM {base_table}"

        # --- Step 2: Add JOIN clauses ---
        for join in join_plan:
            join_clause = f"{join['join_type']} {join['to_table']} ON {join['on']}"
            sql += f"\n{join_clause}"

        # Terminate with semicolon
        sql += ";"

        return sql
