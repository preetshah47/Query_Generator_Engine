from typing import List, Dict, Any


class FieldPathParser:
    def __init__(self):
        pass

    def parse(self, fields: List[str]) -> List[List[str]]:
        """
        Converts dot-notation field strings into lists of field segments.
        - Input: ["partner_id.name", "name"]
        - Output: [["partner_id", "name"], ["name"]]
        """
        parsed = []
        for f in fields:
            path = [segment.strip() for segment in f.split(".") if segment.strip() != ""]
            parsed.append(path)
        return parsed

    def build_access_tree(self, parsed_fields: List[List[str]]) -> Dict[str, Any]:
        """
        Builds a nested dictionary (access tree) representing field relationships.

        Example:
        Input:
            [["name"], ["partner_id", "name"], ["partner_id", "country_id", "code"]]

        Output:
            {
                "name": {},
                "partner_id": {
                    "name": {},
                    "country_id": {"code": {}}
                }
            }
        """
        tree: Dict[str, Any] = {}
        for path in parsed_fields:
            node = tree
            for segment in path:
                if segment not in node:
                    node[segment] = {}
                node = node[segment]
        return tree