import unittest
from ethical_recon_tool import LinkedList  # Assuming your main script is named scanner.py

class TestCustomDataStructure(unittest.TestCase):

    def setUp(self):
        """Runs before every test. Creates a fresh list."""
        self.test_list = LinkedList()

    def test_list_is_empty_initially(self):
        """Check if the list starts empty."""
        self.assertIsNone(self.test_list.head)

    def test_insert_single_item(self):
        """Check if we can add one item."""
        self.test_list.insert("Port 80 Open")
        self.assertEqual(self.test_list.head.data, "Port 80 Open")

    def test_insert_multiple_items(self):
        """Check if the links connect correctly."""
        self.test_list.insert("Item 1")
        self.test_list.insert("Item 2")
        
        # Check first node
        self.assertEqual(self.test_list.head.data, "Item 1")
        # Check that first node points to second node
        self.assertEqual(self.test_list.head.next.data, "Item 2")
        # Check that second node points to None (end of list)
        self.assertIsNone(self.test_list.head.next.next)

    def test_to_text_format(self):
        """Check if the string conversion works for the report."""
        self.test_list.insert("Result A")
        self.test_list.insert("Result B")
        expected_output = "Result A\nResult B\n"
        self.assertEqual(self.test_list.to_text(), expected_output)

if __name__ == '__main__':
    unittest.main()