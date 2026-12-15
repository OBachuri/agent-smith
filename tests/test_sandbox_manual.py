import unittest

from mcp.types import Tool

from sandbox import get_python_type, manual, schema_to_signature


class ManualSignatureTests(unittest.TestCase):
    def make_tool(
        self, properties: dict, required: list[str] | None = None
    ) -> Tool:
        return Tool.model_validate({
            "name": "list_files",
            "description": "List matching files.",
            "inputSchema": {
                "type": "object",
                "properties": properties,
                "required": required or [],
            },
        })

    def test_optional_parameters_do_not_imply_nullable(self) -> None:
        tool = self.make_tool({
            "directory": {"type": "string"},
            "pattern": {"type": "string"},
        })

        signature = schema_to_signature(tool)

        self.assertIn("directory: str = ...", signature)
        self.assertIn("pattern: str = ...", signature)
        self.assertNotIn("str | None", signature)

    def test_optional_nullable_type_is_preserved(self) -> None:
        prop = {"anyOf": [{"type": "string"}, {"type": "null"}]}
        self.assertEqual(get_python_type(prop), "str | None")

        tool = self.make_tool({"pattern": prop})
        self.assertIn("pattern: str | None = ...", schema_to_signature(tool))

    def test_required_nullable_parameter_has_no_optional_default(self) -> None:
        prop = {"anyOf": [{"type": "string"}, {"type": "null"}]}
        tool = self.make_tool({"pattern": prop}, required=["pattern"])
        self.assertIn("pattern: str | None", schema_to_signature(tool))
        self.assertNotIn("pattern: str | None =", schema_to_signature(tool))

    def test_defaults_respect_top_level_nullability(self) -> None:
        tool = self.make_tool({
            "directory": {"type": "string", "default": "."},
            "pattern": {"type": ["string", "null"], "default": None},
            "items": {
                "type": "array",
                "items": {"type": ["string", "null"]},
                "default": None,
            },
        })

        signature = schema_to_signature(tool)
        self.assertIn("directory: str = '.'", signature)
        self.assertIn("pattern: str | None = None", signature)
        self.assertIn("items: list[str | None] = ...", signature)

    def test_manual_explains_omission_instead_of_none(self) -> None:
        tool = self.make_tool({"directory": {"type": "string"}})
        rendered = manual([tool], {"list_files": "list_files"})
        self.assertIn("Optional parameters may be omitted", rendered)
        self.assertIn("do not pass None unless", rendered)


if __name__ == "__main__":
    unittest.main()
