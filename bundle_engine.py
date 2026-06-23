
class BundleEngine:

    @staticmethod
    def recommend(profit):

        if profit > 20000:
            return "Premium bundle"
        elif profit > 10000:
            return "Standard bundle"
        return "Basic bundle"
