import ast
import unittest

from blueprint_engine import SECTIONS, build_blueprint, format_blueprint
from generator_engine import generate_app_code
from project_schema import normalize_project, validate_project
from template_catalog import infer_template_id


class SmartBlueprintTests(unittest.TestCase):
    def setUp(self):
        self.shop = {
            "id": "shop-test",
            "name": "NexGen Shop Manager",
            "description": "Manage products, stock, sales and expenses offline.",
            "target": "Small shop owners in Zimbabwe",
            "app_type": "Business",
            "features": "product_catalogue, stock_tracking, record_sales",
            "template_id": "shop_inventory",
        }

    def test_generates_all_sixteen_suggested_sections(self):
        blueprint = build_blueprint(self.shop)
        self.assertEqual(len(blueprint["sections"]), 16)
        self.assertEqual([item["title"] for item in blueprint["sections"]], SECTIONS)
        self.assertTrue(all(item["status"] == "suggested" for item in blueprint["sections"]))
        self.assertIn("Suggestions", format_blueprint(blueprint))

    def test_shop_blueprint_keeps_currencies_separate(self):
        blueprint = build_blueprint(self.shop)
        workflow = " ".join(blueprint["sections"][7]["items"])
        self.assertIn("USD and ZiG transactions separate", workflow)
        self.assertIn("stock reaches", workflow)

    def test_template_inference_does_not_force_every_idea_into_shop(self):
        self.assertIsNone(infer_template_id(
            "School Attendance Tracker", "Student records and attendance", "Education"
        ))
        self.assertEqual(infer_template_id(
            "NexGen Shop Manager", "Manage products and stock", "Business"
        ), "shop_inventory")
        self.assertEqual(infer_template_id(
            "School App", "", "Education", "shop_inventory"
        ), "shop_inventory")

    def test_non_shop_blueprint_uses_generic_workflows(self):
        blueprint = build_blueprint({
            "id": "school-test",
            "name": "School Attendance Tracker",
            "description": "Record student attendance",
            "target": "Teachers",
            "app_type": "Education",
            "features": "student_records, attendance",
            "template_id": None,
        })
        screens = " ".join(blueprint["sections"][5]["items"])
        self.assertIn("Main records", screens)
        self.assertNotIn("Products", screens)

    def test_user_inputs_are_preserved(self):
        blueprint = build_blueprint(self.shop)
        self.assertEqual(blueprint["user_inputs"]["name"], self.shop["name"])
        self.assertEqual(blueprint["user_inputs"]["features"], [
            "product_catalogue", "stock_tracking", "record_sales"
        ])

    def test_generated_app_source_is_valid_python(self):
        blueprint_text = format_blueprint(build_blueprint(self.shop))
        generated = generate_app_code({
            "name": self.shop["name"],
            "description": self.shop["description"],
            "blueprint_text": blueprint_text,
        })
        compile(generated, "generated_app.py", "exec")
        module = ast.parse(generated)
        specification = next(
            node for node in module.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "APP_SPECIFICATION"
                    for target in node.targets)
        )
        self.assertIsNotNone(specification)
        self.assertIn("IDEA2APK COMPLETE APP BLUEPRINT", ast.literal_eval(specification.value))

    def test_project_schema_preserves_approved_blueprint(self):
        blueprint = build_blueprint(self.shop)
        blueprint_text = format_blueprint(blueprint)
        project = normalize_project({
            **self.shop,
            "blueprint": blueprint,
            "blueprint_text": blueprint_text,
            "blueprint_approved": True,
        })
        errors, _warnings = validate_project(project)
        self.assertEqual(errors, [])
        self.assertTrue(project["blueprint_approved"])
        self.assertEqual(project["blueprint_text"], blueprint_text)
        self.assertEqual(project["blueprint"]["version"], 2)


if __name__ == "__main__":
    unittest.main()
