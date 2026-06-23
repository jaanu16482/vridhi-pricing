
class PricingRules:

    @staticmethod
    def evaluate(expected_price, recommended_price):

        if expected_price < recommended_price * 0.9:
            return "underpriced"
        elif expected_price > recommended_price * 1.1:
            return "overpriced"
        return "optimal"
