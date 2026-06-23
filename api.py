
from fastapi import APIRouter
from pydantic import BaseModel
from demand_model import DemandModel
from optimizer import PriceOptimizer
from pricing_rules import PricingRules
from bundle_engine import BundleEngine

router = APIRouter()

class PricingRequest(BaseModel):
    category: str
    cost: float
    inventory: int
    expected_price: float
    marketing_spend: float
    external_factor: float
    model_type: str = "rf"

@router.post("/price")
def get_price_recommendation(req: PricingRequest):

    demand_model = DemandModel(model_type=req.model_type)
    demand_model.load()

    optimizer = PriceOptimizer(demand_model)

    recommended_price, profit = optimizer.optimize(
        req.category,
        req.cost,
        req.inventory,
        req.marketing_spend,
        req.external_factor
    )

    status = PricingRules.evaluate(
        req.expected_price,
        recommended_price
    )

    bundle = BundleEngine.recommend(profit)

    return {
        "recommended_price": recommended_price,
        "profit_estimate": profit,
        "status": status,
        "bundle_recommendation": bundle
    }
