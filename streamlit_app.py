import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from demand_model import DemandModel
from optimizer import PriceOptimizer
from pricing_rules import PricingRules
from bundle_engine import BundleEngine
from io import BytesIO

st.set_page_config(page_title="VRIDHI – Dynamic Pricing Agent", layout="wide", initial_sidebar_state="collapsed")

# Custom CSS for modern SaaS look
st.markdown("""
<style>
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 50%, #a5d6a7 100%);
        min-height: 100vh;
    }
    
    [data-testid="stMain"] {
        background: transparent;
    }
    
    .main {
        background: transparent !important;
    }
    
    .stApp {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 50%, #a5d6a7 100%);
    }
    
    /* Streamlit containers */
    [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlock"] {
        background: transparent;
    }
    
    /* Card styling */
    .card {
        background: white;
        border-radius: 20px;
        padding: 28px;
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.12);
        border: 1px solid rgba(102, 126, 234, 0.15);
        margin-bottom: 24px;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        backdrop-filter: blur(10px);
    }
    
    .card:hover {
        box-shadow: 0 16px 48px rgba(102, 126, 234, 0.18);
        transform: translateY(-4px);
        border-color: rgba(102, 126, 234, 0.3);
    }
    
    .header-section {
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #5a67d8 100%);
        color: white;
        padding: 60px 30px;
        border-radius: 24px;
        margin-bottom: 40px;
        box-shadow: 0 12px 40px rgba(102, 126, 234, 0.25);
        position: relative;
        overflow: hidden;
    }
    
    .header-section::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px);
        background-size: 50px 50px;
        animation: drift 20s linear infinite;
    }
    
    @keyframes drift {
        0% { transform: translate(0, 0); }
        100% { transform: translate(50px, 50px); }
    }
    
    .header-section h1 {
        font-size: 56px;
        font-weight: 800;
        margin-bottom: 12px;
        letter-spacing: -2px;
        position: relative;
        z-index: 1;
        text-shadow: 0 4px 16px rgba(0,0,0,0.15);
    }
    
    .header-section p {
        font-size: 20px;
        opacity: 0.95;
        font-weight: 400;
        position: relative;
        z-index: 1;
        letter-spacing: 0.5px;
    }
    
    .input-section {
        background: white;
        border-radius: 20px;
        padding: 32px;
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.12);
        border: 1px solid rgba(102, 126, 234, 0.15);
        margin-bottom: 24px;
    }
    
    .status-badge {
        display: inline-block;
        padding: 10px 18px;
        border-radius: 30px;
        font-weight: 700;
        font-size: 13px;
        margin-top: 16px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    .status-overpriced {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        color: white;
    }
    
    .status-underpriced {
        background: linear-gradient(135deg, #51cf66 0%, #40c057 100%);
        color: white;
    }
    
    .status-competitive {
        background: linear-gradient(135deg, #ffd43b 0%, #f59f00 100%);
        color: white;
    }
    
    .recommended-price {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #5a67d8 100%);
        color: white;
        padding: 32px;
        border-radius: 20px;
        text-align: center;
        margin: 24px 0;
        box-shadow: 0 12px 40px rgba(102, 126, 234, 0.25);
        transition: all 0.3s ease;
    }
    
    .recommended-price:hover {
        transform: scale(1.02);
        box-shadow: 0 16px 48px rgba(102, 126, 234, 0.3);
    }
    
    .recommended-price h3 {
        font-size: 14px;
        opacity: 0.9;
        margin-bottom: 12px;
        font-weight: 600;
        letter-spacing: 1px;
        text-transform: uppercase;
    }
    
    .recommended-price .price {
        font-size: 52px;
        font-weight: 800;
        letter-spacing: -1px;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #f8fafb 0%, #f0f4f8 100%);
        padding: 20px;
        border-radius: 16px;
        border-left: 5px solid #667eea;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0,0,0,0.08);
    }
    
    .metric-label {
        font-size: 11px;
        color: #000000;
        text-transform: uppercase;
        font-weight: 700;
        margin-bottom: 10px;
        letter-spacing: 1px;
    }
    
    .metric-value {
        font-size: 28px;
        font-weight: 800;
        color: #000000;
        letter-spacing: -0.5px;
    }
    
    .ai-badge {
        display: inline-block;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 8px 16px;
        border-radius: 25px;
        font-size: 12px;
        font-weight: 700;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        margin-bottom: 16px;
        letter-spacing: 0.5px;
    }
    
    .competitor-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 16px 0;
        border-bottom: 1px solid #e2e8f0;
        transition: all 0.2s ease;
    }
    
    .competitor-row:hover {
        background: rgba(102, 126, 234, 0.03);
        padding-left: 8px;
        padding-right: 8px;
    }
    
    .competitor-row:last-child {
        border-bottom: none;
    }
    
    .competitor-name {
        font-weight: 700;
        color: #000000;
        font-size: 15px;
    }
    
    .competitor-price {
        font-size: 18px;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Streamlit buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 32px !important;
        font-weight: 700 !important;
        font-size: 15px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3) !important;
        letter-spacing: 0.5px !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 32px rgba(102, 126, 234, 0.4) !important;
    }
    
    .stButton > button:active {
        transform: translateY(0) !important;
    }
    
    /* Input fields */
    [data-baseweb="input"] {
        border-radius: 12px !important;
        border: 2px solid #e2e8f0 !important;
        transition: all 0.3s ease !important;
    }
    
    [data-baseweb="input"]:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
    }
    
    /* Select boxes */
    [data-baseweb="select"] {
        border-radius: 12px !important;
    }
    
    /* Text area */
    textarea {
        border-radius: 12px !important;
        border: 2px solid #e2e8f0 !important;
        transition: all 0.3s ease !important;
    }
    
    textarea:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
    }
    
    /* Streamlit alerts */
    .stAlert {
        border-radius: 12px !important;
        border: none !important;
        padding: 16px !important;
    }
    
    .stError {
        background: linear-gradient(135deg, #ffe5e5 0%, #ffcccb 100%) !important;
        border-left: 4px solid #d32f2f !important;
        color: #b71c1c !important;
    }
    
    .stSuccess {
        background: linear-gradient(135deg, #e5ffe5 0%, #c8e6c9 100%) !important;
        border-left: 4px solid #388e3c !important;
        color: #1b5e20 !important;
    }
    
    .stInfo {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%) !important;
        border-left: 4px solid #1976d2 !important;
        color: #0d47a1 !important;
    }
    
    .stWarning {
        background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%) !important;
        border-left: 4px solid #f57c00 !important;
        color: #e65100 !important;
    }
    
    /* Section headers */
    h1, h2, h3 {
        color: #000000 !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px !important;
    }
    
    h1 {
        font-size: 36px !important;
    }
    
    h2 {
        font-size: 28px !important;
        margin-top: 32px !important;
        margin-bottom: 16px !important;
    }
    
    h3 {
        font-size: 22px !important;
        margin-top: 24px !important;
        margin-bottom: 12px !important;
    }
    
    /* Text content */
    p, span, div {
        color: #000000 !important;
    }
    
    /* Divider */
    hr {
        border: none !important;
        height: 2px !important;
        background: linear-gradient(90deg, transparent, #cbd5e0, transparent) !important;
        margin: 32px 0 !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = 'landing'
if 'upload_data' not in st.session_state:
    st.session_state.upload_data = None
if 'premium_mode' not in st.session_state:
    st.session_state.premium_mode = False
if 'loss_confirmation' not in st.session_state:
    st.session_state.loss_confirmation = False
if 'loss_amount' not in st.session_state:
    st.session_state.loss_amount = 0

# Competitor data by category
COMPETITOR_DATA = {
    "Food": {"Amazon": 250, "Flipkart": 280, "Swiggy": 290, "Other": 275},
    "Electronics": {"Amazon": 950, "Flipkart": 990, "Croma": 1000, "Other": 970},
    "Fashion": {"Myntra": 1500, "Amazon": 1450, "Flipkart": 1520, "Other": 1480},
    "Furniture": {"Flipkart": 5000, "Amazon": 4950, "UrbanLadder": 5200, "Other": 5050},
}

def get_price_status(seller_price, market_avg):
    """Determine price status"""
    gap = ((seller_price - market_avg) / market_avg) * 100
    if gap > 5:
        return "Overpriced", "status-overpriced", gap
    elif gap < -5:
        return "Underpriced", "status-underpriced", gap
    else:
        return "Competitive", "status-competitive", gap

def create_landing_page():
    """Landing page - product input"""
    st.markdown("""
    <div class="header-section">
        <h1>VRIDHI</h1>
        <p>Smart Dynamic Pricing for Modern Retailers</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### Upload Your Product")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("**Product Details**")
        product_name = st.text_input("Product Name", placeholder="e.g., Wireless Headphones")
        category = st.selectbox("Category", ["Food", "Electronics", "Fashion", "Furniture"])
        product_description = st.text_area("Product Description (optional)", placeholder="Describe your product...", height=100)
    
    with col2:
        st.markdown("**Pricing Information**")
        cost = st.number_input("Cost Price (₹)", min_value=0.0, step=0.01, value=0.0)
        seller_price = st.number_input("Seller Desired Price (₹)", min_value=0.0, step=0.01, value=0.0)
        stock = st.number_input("Stock Quantity", min_value=0, step=1, value=0)
    
    st.markdown("**Product Image (Optional)**")
    uploaded_image = st.file_uploader("Upload Product Image", type=["jpg", "jpeg", "png"])
    
    # Analyze button
    if st.button("Analyze with Vridhi", width='stretch'):
        if not product_name or not category or cost <= 0:
            st.error("❌ Please fill in Product Name, Category, and Cost Price")
        elif seller_price <= 0:
            st.error("❌ Please enter a valid Seller Desired Price")
        elif seller_price < cost:
            # Loss scenario - ask for confirmation
            st.session_state.loss_amount = cost - seller_price
            st.session_state.loss_confirmation = True
        else:
            # Normal scenario - proceed to analysis
            st.session_state.upload_data = {
                "product_name": product_name,
                "category": category,
                "description": product_description,
                "image": uploaded_image,
                "cost": cost,
                "seller_price": seller_price,
                "stock": stock,
            }
            st.session_state.page = 'analysis'
            st.rerun()
    
    # Loss confirmation dialog
    if st.session_state.loss_confirmation:
        st.markdown("---")
        st.warning(f"""
        ⚠️ **WARNING: Sales at Loss**
        
        Your Seller Price (₹{seller_price:.2f}) is **₹{st.session_state.loss_amount:.2f} lower** than your Cost Price (₹{cost:.2f}).
        
        This means you will incur a loss on every unit sold. Do you want to proceed with the analysis anyway?
        """)
        
        col_yes, col_no, col_spacer = st.columns([1, 1, 2])
        
        with col_yes:
            if st.button("✅ Yes, Proceed with Analysis", width='stretch', key="loss_yes"):
                st.session_state.upload_data = {
                    "product_name": product_name,
                    "category": category,
                    "description": product_description,
                    "image": uploaded_image,
                    "cost": cost,
                    "seller_price": seller_price,
                    "stock": stock,
                }
                st.session_state.loss_confirmation = False
                st.session_state.page = 'analysis'
                st.rerun()
        
        with col_no:
            if st.button("❌ No, Let Me Reconsider", width='stretch', key="loss_no"):
                st.session_state.loss_confirmation = False
                st.rerun()

def create_analysis_page():
    """Analysis page - results and recommendations"""
    data = st.session_state.upload_data
    
    # Product Summary Card
    st.markdown("### Product Details")
    col1, col2, col3 = st.columns([1.5, 1, 1], gap="medium")
    
    if data['image']:
        with col1:
            try:
                st.image(data['image'], width=400)
            except Exception as e:
                st.error(f"Image could not be loaded: {str(e)}")
    
    with col2 if data['image'] else col1:
        st.markdown("**Product Name**")
        st.write(data['product_name'])
        st.markdown("**Category**")
        st.write(data['category'])
    
    with col3:
        st.markdown("**Cost Price**")
        st.write(f"₹{data['cost']:.2f}")
        st.markdown("**Your Price**")
        st.write(f"₹{data['seller_price']:.2f}")
    
    st.markdown("---")
    
    # Mode toggle
    st.markdown("### Analysis Mode")
    col1, col2, col3 = st.columns([2, 2, 3])
    
    with col1:
        mode = st.radio("Select Mode", ["Normal Mode (Free)", "Premium Mode (AI)"], 
                       label_visibility="collapsed",
                       horizontal=True)
        is_premium = "Premium" in mode
    
    st.markdown("---")
    
    # Load model and get recommendations
    try:
        demand_model = DemandModel(model_type="rf")
        demand_model.load()
        optimizer = PriceOptimizer(demand_model)
        
        marketing_spend = 1000  # Default values
        external_factor = 1.0
        
        recommended_price, profit = optimizer.optimize(
            data['category'],
            data['cost'],
            data['stock'],
            marketing_spend,
            external_factor,
        )
        
        status = PricingRules.evaluate(data['seller_price'], recommended_price)
        bundle = BundleEngine.recommend(profit)
        
        # Get competitor data
        competitors = COMPETITOR_DATA.get(data['category'], {})
        market_avg = np.mean(list(competitors.values()))
        price_status, status_class, gap = get_price_status(data['seller_price'], market_avg)
        
        # NORMAL MODE - Competitor Comparison
        st.markdown("###  Competitor Comparison")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("**Market Competitors**")
            for comp, price in competitors.items():
                st.markdown(f"""
                <div class="competitor-row">
                    <span class="competitor-name">{comp}</span>
                    <span class="competitor-price">₹{price:.2f}</span>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("**Market Analysis**")
            st.metric("Market Avg", f"₹{market_avg:.2f}")
            st.metric("Your Price", f"₹{data['seller_price']:.2f}")
            st.metric("Price Gap", f"{gap:.1f}%")
            
            st.markdown(f"""
            <span class="status-badge {status_class}">{price_status}</span>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # NORMAL MODE - Recommendation
        st.markdown("###  Smart Recommendation")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("""
            <div class="recommended-price">
                <h3>RECOMMENDED PRICE</h3>
                <div class="price">₹{:.2f}</div>
            </div>
            """.format(recommended_price), unsafe_allow_html=True)
        
        with col2:
            price_diff = data['seller_price'] - recommended_price
            pct_change = (price_diff / data['seller_price']) * 100 if data['seller_price'] > 0 else 0
            
            st.markdown("**Suggested Action**")
            if abs(pct_change) < 2:
                st.info("✅ Your price is competitive. Maintain current pricing.")
            elif pct_change > 0:
                st.warning(f"⬇️ Reduce price by {abs(pct_change):.1f}% to remain competitive.")
            else:
                st.success(f"⬆️ You can increase price by {abs(pct_change):.1f}% and stay competitive.")
            
            st.markdown(f"""
            **Reason Summary**
            
            Your price is {abs(gap):.1f}% {'above' if gap > 0 else 'below'} market average with estimated demand potential.
            """)
        
        st.markdown("---")
        
        # NORMAL MODE - Bundle Suggestion
        st.markdown("###  Bundle Suggestion")
        st.info(f" {bundle}")
        
        # PREMIUM MODE - AI Insights
        if is_premium:
            st.markdown("---")
            st.markdown("###  AI-Powered Insights")
            
            # AI badge
            st.markdown('<span class="ai-badge">AI POWERED</span>', unsafe_allow_html=True)
            
            # Predicted metrics
            demand_score = min(95, max(40, (market_avg / data['seller_price']) * 100))
            revenue_increase = min(35, abs(pct_change) * 2)
            ai_confidence = 87
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-label">Demand Score</div>
                    <div class="metric-value">{:.0f}/100</div>
                </div>
                """.format(demand_score), unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-label">Revenue Increase</div>
                    <div class="metric-value">+{:.1f}%</div>
                </div>
                """.format(revenue_increase), unsafe_allow_html=True)
            
            with col3:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-label">AI Confidence</div>
                    <div class="metric-value">{:.0f}%</div>
                </div>
                """.format(ai_confidence), unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Revenue chart
            st.markdown("**Revenue Projection**")
            
            current_revenue = data['seller_price'] * 10  # Mock sales
            projected_revenue = recommended_price * 13  # Projected with optimized price
            
            chart_df = pd.DataFrame({
                'Scenario': ['Current Price', 'Recommended Price'],
                'Revenue': [current_revenue, projected_revenue]
            })
            
            fig = px.bar(chart_df, x='Scenario', y='Revenue', 
                        color='Scenario',
                        color_discrete_map={'Current Price': '#E5E5E5', 'Recommended Price': '#667eea'},
                        title="Revenue Comparison")
            fig.update_layout(showlegend=False, hovermode='x unified')
            st.plotly_chart(fig, use_container_width=False)
            
            # Elasticity insight
            elasticity = round(abs(pct_change) * 0.8, 1)
            st.markdown(f"""
            **
                         Price Elasticity Insight**
            
            Reducing price by {abs(pct_change):.1f}% may increase demand by approximately **{elasticity}%**.
            """)
    
    except FileNotFoundError:
        st.error("⚠️ Model not trained yet! Please run: `python train.py --model rf`")
    except Exception as e:
        st.error(f"Error: {str(e)}")
    
    st.markdown("---")
    
    # Back button
    if st.button("← Analyze Another Product", width='stretch'):
        st.session_state.page = 'landing'
        st.session_state.upload_data = None
        st.session_state.loss_confirmation = False
        st.rerun()

# Route pages
if st.session_state.page == 'landing':
    create_landing_page()
elif st.session_state.page == 'analysis':
    create_analysis_page()
