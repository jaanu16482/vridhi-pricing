
import numpy as np

class PriceOptimizer:

    def __init__(self, demand_model):
        self.demand_model = demand_model

    def optimize(self, category, cost, inventory, marketing_spend, external_factor):

        floor = cost * 1.05
        ceiling = cost * 3.0

        prices = np.linspace(floor, ceiling, 80)

        best_price = None
        best_profit = -1

        for price in prices:

            predicted_sales = self.demand_model.predict(
                category,
                price,
                marketing_spend,
                external_factor
            )

            sales = min(predicted_sales, inventory)
            profit = (price - cost) * sales

            if profit > best_profit:
                best_profit = profit
                best_price = price

        return best_price, best_profit
