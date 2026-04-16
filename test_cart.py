import pytest
from cart import ShoppingCart


# ---------------------------------------------------------------------------
# add_item tests
# ---------------------------------------------------------------------------

class TestAddItem:
    def test_add_new_item(self):
        cart = ShoppingCart()
        cart.add_item("apple", 1.50, 2)
        assert cart._items["apple"]["quantity"] == 2
        assert cart._items["apple"]["price"] == 1.50

    def test_add_existing_item_increases_quantity(self):
        """BUG #1: quantity = quantity instead of += quantity"""
        cart = ShoppingCart()
        cart.add_item("apple", 1.50, 2)
        cart.add_item("apple", 1.50, 3)
        assert cart._items["apple"]["quantity"] == 5  # fails with buggy code (returns 3)

    def test_add_item_zero_quantity_raises(self):
        cart = ShoppingCart()
        with pytest.raises(ValueError, match="Quantity must be a positive integer."):
            cart.add_item("apple", 1.50, 0)

    def test_add_item_negative_quantity_raises(self):
        cart = ShoppingCart()
        with pytest.raises(ValueError):
            cart.add_item("apple", 1.50, -1)

    def test_add_item_negative_price_raises(self):
        cart = ShoppingCart()
        with pytest.raises(ValueError, match="Price cannot be negative."):
            cart.add_item("apple", -1.0, 1)

    def test_add_item_zero_price_allowed(self):
        cart = ShoppingCart()
        cart.add_item("free_sample", 0.0, 1)
        assert "free_sample" in cart._items


# ---------------------------------------------------------------------------
# remove_item tests
# ---------------------------------------------------------------------------

class TestRemoveItem:
    def test_remove_existing_item(self):
        cart = ShoppingCart()
        cart.add_item("pen", 2.0, 1)
        cart.remove_item("pen")
        assert "pen" not in cart._items

    def test_remove_nonexistent_item_raises(self):
        cart = ShoppingCart()
        with pytest.raises(KeyError, match="ghost"):
            cart.remove_item("ghost")


# ---------------------------------------------------------------------------
# apply_discount tests
# ---------------------------------------------------------------------------

class TestApplyDiscount:
    def test_invalid_code_raises(self):
        cart = ShoppingCart()
        cart.add_item("item", 10.0, 1)
        with pytest.raises(ValueError, match="not a valid discount code"):
            cart.apply_discount("INVALID")

    def test_discount_applied_when_above_minimum(self):
        cart = ShoppingCart()
        cart.add_item("item", 100.0, 1)
        cart.apply_discount("SAVE20")  # min_order = 50
        assert cart._discount is not None

    def test_discount_at_exact_minimum_order(self):
        """BUG #2: > instead of >= for min_order check"""
        cart = ShoppingCart()
        cart.add_item("book", 30.0, 1)
        # FLAT5 requires min_order=30.0 — exact match should be allowed
        cart.apply_discount("FLAT5")  # fails with buggy code
        assert cart._discount is not None

    def test_discount_below_minimum_raises(self):
        cart = ShoppingCart()
        cart.add_item("item", 20.0, 1)
        with pytest.raises(ValueError, match="minimum order"):
            cart.apply_discount("FLAT5")  # min_order = 30


# ---------------------------------------------------------------------------
# get_total tests
# ---------------------------------------------------------------------------

class TestGetTotal:
    def test_total_no_discount(self):
        cart = ShoppingCart()
        cart.add_item("item", 10.0, 3)
        assert cart.get_total() == 30.0

    def test_total_with_fixed_discount(self):
        cart = ShoppingCart()
        cart.add_item("item", 40.0, 1)
        cart.apply_discount("FLAT5")  # -5 fixed
        assert cart.get_total() == 35.0

    def test_total_with_percent_discount(self):
        """BUG #3: // 100 (integer div) instead of / 100"""
        cart = ShoppingCart()
        cart.add_item("item", 100.0, 1)
        cart.apply_discount("SAVE10")  # 10% off → should be 90.0
        assert cart.get_total() == 90.0  # fails with buggy code (returns 100.0)

    def test_total_never_negative(self):
        cart = ShoppingCart()
        cart.add_item("item", 3.0, 1)
        cart.apply_discount("FLAT5")  # -5 on a $3 order
        assert cart.get_total() == 0.0

    def test_total_empty_cart(self):
        cart = ShoppingCart()
        assert cart.get_total() == 0.0


# ---------------------------------------------------------------------------
# clear tests
# ---------------------------------------------------------------------------

class TestClear:
    def test_clear_removes_all_items(self):
        cart = ShoppingCart()
        cart.add_item("a", 1.0)
        cart.add_item("b", 2.0)
        cart.clear()
        assert cart._items == {}

    def test_total_after_clear_is_zero(self):
        cart = ShoppingCart()
        cart.add_item("a", 10.0)
        cart.clear()
        assert cart.get_total() == 0.0


# ---------------------------------------------------------------------------
# get_item_count tests
# ---------------------------------------------------------------------------

class TestGetItemCount:
    def test_get_item_count_raises_not_implemented(self):
        """BUG #4: method not implemented"""
        cart = ShoppingCart()
        cart.add_item("a", 1.0, 3)
        with pytest.raises(NotImplementedError):
            cart.get_item_count()
