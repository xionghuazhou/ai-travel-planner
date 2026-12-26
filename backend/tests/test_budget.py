"""Budget warnings in the final itinerary response."""
import unittest

from app.agent.nodes import generate_response


class ItineraryBudgetTest(unittest.IsolatedAsyncioTestCase):
    async def response_for(self, budget):
        state = {
            "budget": budget,
            "travelers": 2,
            "draft_itinerary": {
                "content": "两日行程",
                "days": [
                    {"spots": [{"estimated_cost": 40}, {"estimated_cost": 20}]},
                    {"spots": [
                        {"estimated_cost": "50"},
                        {"estimated_cost": "待定"},
                        {"name": "公园"},
                    ]},
                ],
            },
        }
        result = await generate_response(state)
        return result["response"]

    async def test_warns_when_combined_spot_costs_exceed_budget(self):
        response = await self.response_for(100)
        self.assertIn("两日行程", response)
        self.assertIn("预算提醒", response)
        self.assertIn("110 元", response)
        self.assertIn("预算 100 元", response)
        self.assertIn("超出 10 元", response)

    async def test_no_warning_within_budget_or_without_a_limit(self):
        for budget in (120, 110, None, 0):
            with self.subTest(budget=budget):
                self.assertEqual(await self.response_for(budget), "两日行程")
