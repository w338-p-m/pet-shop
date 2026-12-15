"""Unit tests for the order state machine."""

from types import SimpleNamespace
import unittest

from order_states import OrderStatus, transition_order


class OrderStateMachineTest(unittest.TestCase):
    def test_full_completion_chain(self):
        order = SimpleNamespace(status=OrderStatus.PENDING)
        for target in (
            OrderStatus.PAID,
            OrderStatus.SHIPPED,
            OrderStatus.COMPLETED,
        ):
            transition_order(order, target)
            self.assertEqual(order.status, target)

    def test_pending_can_be_cancelled(self):
        order = SimpleNamespace(status=OrderStatus.PENDING)
        transition_order(order, OrderStatus.CANCELLED)
        self.assertEqual(order.status, OrderStatus.CANCELLED)

    def test_invalid_transitions(self):
        invalid_pairs = [
            (OrderStatus.PENDING, OrderStatus.SHIPPED),
            (OrderStatus.PAID, OrderStatus.CANCELLED),
            (OrderStatus.COMPLETED, OrderStatus.PENDING),
            (OrderStatus.CANCELLED, OrderStatus.PAID),
        ]
        for current, target in invalid_pairs:
            with self.subTest(current=current, target=target):
                order = SimpleNamespace(status=current)
                with self.assertRaises(ValueError):
                    transition_order(order, target)


if __name__ == "__main__":
    unittest.main()
