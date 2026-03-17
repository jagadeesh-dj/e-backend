import unittest
from your_app.models import Category

class TestCategoryModel(unittest.TestCase):
    def test_valid_category_creation(self):
        category = Category(name="Electronics", description="Electronics products")
        category.full_clean()
        self.assertTrue(category.id > 0)

    def test_invalid_category_missing_name(self):
        category = Category(description="Electronics products")
        with self.assertRaises(ValueError):
            category.full_clean()

    def test_invalid_category_name_length(self):
        category = Category(name="InvalidNameTooLong1234567890", description="Desc")
        with self.assertRaises(ValueError):
            category.full_clean()

    def test_category_relationships(self):
        parent = Category(name="Parent")
        parent.full_clean()
        child = Category(name="Child", parent=parent)
        child.full_clean()
        self.assertEqual(child.parent, parent)

if __name__ == '__main__':
    unittest.main()