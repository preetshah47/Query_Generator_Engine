from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Any, Dict

from engine import (
    ResponseBuilder,
    RequestValidator,
    FieldPathParser,
    MetadataResolver,
    JoinPlanner,
    SQLBuilder,
    SQLAssembler,
    DatabaseExecutor,
)
from common.exceptions import ValidationError

router = APIRouter()


class GenerateSQLRequest(BaseModel):
    base_table: str
    fields: List[str]


@router.post("/generate-sql")
def generate_sql(request: GenerateSQLRequest) -> Dict[str, Any]:
    """
    Validate request, build field access tree, resolve metadata,
    produce join plan, build SELECT list and assemble final SQL,
    execute it, and return the result.
    """
    try:
        # validate request and normalize fields
        metadata_resolver = MetadataResolver()
        validator = RequestValidator()
        normalized_fields = validator.validate(
            request.base_table,
            request.fields,
            metadata_resolver=metadata_resolver
        )

        # parse field paths and build access tree
        parser = FieldPathParser()
        parsed_fields = parser.parse(normalized_fields)
        access_tree = parser.build_access_tree(parsed_fields)

        # resolve base table metadata
        table_metadata = metadata_resolver.resolve_table(request.base_table)

        # generate join plan
        join_planner = JoinPlanner()
        join_plan = join_planner.plan(request.base_table, parsed_fields, metadata_resolver)

        # build SELECT list
        sql_builder = SQLBuilder()
        select_list = sql_builder.build_select_list(
            base_table=request.base_table,
            parsed_fields=parsed_fields,
            join_plan=join_plan
        )

         # minimal SQL (builder) — kept for backward compatibility / debugging
        sql_query = sql_builder.build(
            base_table=request.base_table,
            parsed_fields=parsed_fields,
            join_plan=join_plan
        )

        # assemble final SQL from select_list + join_plan (preferred)
        assembler = SQLAssembler()
        sql_query_assembler = assembler.assemble_sql(
            request.base_table,
            select_list,
            join_plan
        )

        # --- Execute SQL and fetch results ---
        db_executor = DatabaseExecutor()
        query_result = db_executor.execute_query(sql_query_assembler)

        # Return the parsed_fields + access tree + metadata + join plan + select list + sql query + results in response
        return ResponseBuilder.success(
            {
                "message": "Request validated, Field Access Tree built, metadata resolved , and sql query generated successfully",
                "base_table": request.base_table.lower(),
                "fields": normalized_fields,
                "parsed_fields": parsed_fields,
                "access_tree": access_tree,
                "metadata": table_metadata,
                "join_plan": join_plan,
                "select_list": select_list,
                "sql_query": sql_query,
                "sql_query_final": sql_query_assembler,
                "query_result": query_result,
            }
        )

    except ValidationError as ve:
        return ResponseBuilder.error(str(ve), code=400)
    except Exception as exc:
        return ResponseBuilder.error(str(exc), code=500)