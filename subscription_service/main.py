"""
Subscription Service for PathWise
Handles subscription plans, payments, and feature access control
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field
from typing import Annotated, Any, Dict, List, Optional, Tuple, Union
from datetime import datetime, timedelta
import os
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import uvicorn
from dotenv import load_dotenv
import secrets
import logging

import httpx

logger = logging.getLogger(__name__)


def _normalize_user_id(v: Any) -> str:
    """Accept string, number, or BSON-style {\"$oid\": \"...\"} from broken client JSON."""
    if v is None:
        raise ValueError("user_id is required")
    if isinstance(v, dict) and "$oid" in v:
        v = v["$oid"]
    s = str(v).strip()
    if not s:
        raise ValueError("user_id is required")
    return s


def _normalize_plan_field(v: Any) -> str:
    if v is None:
        raise ValueError("plan is required")
    s = str(v).strip()
    if not s:
        raise ValueError("plan is required")
    return s


UserIdField = Annotated[str, BeforeValidator(_normalize_user_id)]
PlanIdField = Annotated[str, BeforeValidator(_normalize_plan_field)]

# Load .env from this package (VS / Notepad sometimes save as UTF-16 — try several encodings)
_SERVICE_DIR = Path(__file__).resolve().parent


def _load_dotenv_file(path: Path) -> bool:
    if not path.is_file():
        return False
    for encoding in ("utf-8-sig", "utf-16", "utf-16-le", "utf-16-be", "cp1252"):
        try:
            load_dotenv(path, encoding=encoding)
            return True
        except UnicodeDecodeError:
            continue
        except Exception:
            continue
    return False


try:
    _env_path = _SERVICE_DIR / ".env"
    if not _load_dotenv_file(_env_path):
        load_dotenv(encoding="utf-8-sig")
except Exception as e:
    print(f"Warning: Could not load .env file: {e}")
    print("Using default configuration...")

app = FastAPI(
    title="PathWise Subscription Service",
    description="Subscription management and payment processing",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# PayPal REST (Orders v2 — create + capture). Dashboard: https://developer.paypal.com/dashboard/applications
PAYPAL_CLIENT_ID = os.getenv("PAYPAL_CLIENT_ID", "").strip()
PAYPAL_CLIENT_SECRET = os.getenv("PAYPAL_CLIENT_SECRET", "").strip()
# sandbox | live
PAYPAL_MODE = os.getenv("PAYPAL_MODE", "sandbox").strip().lower()
# Local: skip PayPal API; create-order returns mock ids accepted by capture-payment
PAYPAL_MOCK_MODE = os.getenv("PAYPAL_MOCK_MODE", "").lower() in ("1", "true", "yes")
# Many sandbox apps are US — INR often raises CURRENCY_NOT_SUPPORTED. Use USD unless your account supports INR.
PAYPAL_CURRENCY = os.getenv("PAYPAL_CURRENCY", "USD").strip().upper()
# Plan prices in SUBSCRIPTION_PLANS are INR; when PAYPAL_CURRENCY is USD we convert for the PayPal order only.
PAYPAL_INR_PER_USD = float(os.getenv("PAYPAL_INR_PER_USD", "83") or "83")

# One-line startup hint (no secrets)
if not (PAYPAL_CLIENT_ID and PAYPAL_CLIENT_SECRET):
    print(
        "PayPal: PAYPAL_CLIENT_ID / PAYPAL_CLIENT_SECRET not set or empty — "
        "create-order will use mock checkout until credentials are loaded."
    )


def paypal_api_base() -> str:
    if PAYPAL_MODE == "live":
        return "https://api-m.paypal.com"
    return "https://api-m.sandbox.paypal.com"


def paypal_configured() -> bool:
    return bool(PAYPAL_CLIENT_ID and PAYPAL_CLIENT_SECRET)


async def paypal_get_access_token() -> str:
    if not paypal_configured():
        raise HTTPException(
            status_code=503,
            detail="PayPal is not configured (missing PAYPAL_CLIENT_ID / PAYPAL_CLIENT_SECRET).",
        )
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{paypal_api_base()}/v1/oauth2/token",
            auth=(PAYPAL_CLIENT_ID, PAYPAL_CLIENT_SECRET),
            data={"grant_type": "client_credentials"},
            headers={
                "Accept": "application/json",
                "Accept-Language": "en_US",
            },
            timeout=30.0,
        )
        if r.status_code >= 400:
            raise HTTPException(
                status_code=502,
                detail=f"PayPal auth failed: {r.text}",
            )
        return r.json()["access_token"]


async def paypal_create_remote_order(plan_id: str, user_id: str) -> str:
    token = await paypal_get_access_token()
    amount, currency_code = plan_amount_for_paypal(plan_id)
    plan_data = SUBSCRIPTION_PLANS[plan_id]
    body: Dict[str, Any] = {
        "intent": "CAPTURE",
        "purchase_units": [
            {
                "reference_id": "pathwise_plan",
                "description": plan_data["name"][:127],
                "amount": {"currency_code": currency_code, "value": amount},
                "custom_id": f"{user_id}|{plan_id}"[:127],
            }
        ],
        "application_context": {
            "shipping_preference": "NO_SHIPPING",
            "user_action": "PAY_NOW",
            "brand_name": "PathWise",
        },
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{paypal_api_base()}/v2/checkout/orders",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Prefer": "return=representation",
            },
            json=body,
            timeout=60.0,
        )
        if r.status_code >= 400:
            raise HTTPException(
                status_code=400,
                detail=f"PayPal create order failed: {r.text}",
            )
        data = r.json()
        return str(data["id"])


async def paypal_capture_remote_order(order_id: str) -> Dict[str, Any]:
    token = await paypal_get_access_token()
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{paypal_api_base()}/v2/checkout/orders/{order_id}/capture",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Prefer": "return=representation",
            },
            json={},
            timeout=60.0,
        )
        if r.status_code >= 400:
            raise HTTPException(
                status_code=400,
                detail=f"PayPal capture failed: {r.text}",
            )
        return r.json()


def paypal_extract_capture_id(capture_response: Dict[str, Any]) -> str:
    try:
        return str(
            capture_response["purchase_units"][0]["payments"]["captures"][0]["id"]
        )
    except (KeyError, IndexError, TypeError):
        return "unknown"


def normalize_plan_id(plan: Union[str, None]) -> str:
    if not plan:
        return "free"
    p = str(plan).strip().lower()
    aliases = {
        "pro": "premium",
        "business": "free",
        "advanced": "premium",
        "plus": "enterprise",
    }
    return aliases.get(p, p)


# MongoDB connection
MONGODB_URL = os.getenv("MONGODB_URI") or os.getenv(
    "MONGODB_URL", "mongodb://localhost:27017"
)
client = AsyncIOMotorClient(MONGODB_URL)
db = client.pathwise
subscriptions_collection = db.subscriptions
users_collection = db.users

# Subscription Plans
SUBSCRIPTION_PLANS = {
    "free": {
        "name": "Free Plan",
        "price": 0,
        "price_id": None,
        "features": {
            "roadmaps": 2,
            "projects": 3,
            "resources": 10,
            "opportunities": 0,
            "mentorship": False,
            "advanced_analytics": False,
            "priority_support": False,
            "custom_roadmaps": False
        },
        "description": "Basic access to PathWise features"
    },
    "premium": {
        "name": "Premium Plan",
        "price": 99,  # Price in rupees (₹99)
        "price_display": "₹99/month",
        "features": {
            "roadmaps": -1,  # unlimited
            "projects": -1,  # unlimited
            "resources": -1,  # unlimited
            "opportunities": -1,  # unlimited
            "mentorship": True,
            "advanced_analytics": True,
            "priority_support": True,
            "custom_roadmaps": True
        },
        "description": "Full access to all PathWise features"
    },
    "enterprise": {
        "name": "Enterprise Plan",
        "price": 2999,  # INR per month (PayPal amount string)
        "price_display": "₹2999/month",
        "features": {
            "roadmaps": -1,
            "projects": -1,
            "resources": -1,
            "opportunities": -1,
            "mentorship": True,
            "advanced_analytics": True,
            "priority_support": True,
            "custom_roadmaps": True,
            "team_collaboration": True,
            "api_access": True,
            "white_label": True
        },
        "description": "Advanced features for teams and organizations"
    }
}


def plan_amount_for_paypal(plan_id: str) -> Tuple[str, str]:
    """Amount string + ISO currency for PayPal Orders API. Plan `price` is always INR in our catalog."""
    plan = SUBSCRIPTION_PLANS.get(plan_id)
    if not plan:
        return "0.00", PAYPAL_CURRENCY
    inr = float(plan["price"])
    code = PAYPAL_CURRENCY
    if code == "INR":
        return f"{inr:.2f}", "INR"
    if code == "USD":
        rate = PAYPAL_INR_PER_USD if PAYPAL_INR_PER_USD > 0 else 83.0
        usd = inr / rate
        return f"{max(usd, 0.01):.2f}", "USD"
    # Other supported codes: send same numeric as value (you can extend conversion later)
    return f"{inr:.2f}", code


# Pydantic Models
class SubscriptionPlan(BaseModel):
    plan_id: str
    name: str
    price: float
    features: Dict[str, Any]
    description: str

class UserSubscription(BaseModel):
    model_config = ConfigDict(extra="ignore")

    user_id: str
    plan: str
    status: str  # active, canceled, expired, trial
    start_date: datetime
    end_date: Optional[datetime]
    stripe_subscription_id: Optional[str]
    stripe_customer_id: Optional[str]
    trial_end: Optional[datetime]
    previous_plan: Optional[str] = None  # Track previous plan after cancellation


class CreateOrderRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")

    user_id: UserIdField
    plan: PlanIdField
    email: Optional[str] = None
    name: Optional[str] = None
    contact: Optional[str] = None


class CapturePaymentRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")

    paypal_order_id: str
    user_id: UserIdField
    plan: PlanIdField = Field(..., description="Target plan id, e.g. premium or enterprise")

class PaymentRequest(BaseModel):
    user_id: UserIdField
    plan: PlanIdField
    payment_method: str
    card_number: str
    expiry_month: str
    expiry_year: str
    cvv: str
    cardholder_name: str
    email: str
    phone: str

class FeatureAccess(BaseModel):
    feature: str
    allowed: bool
    current_usage: int
    limit: int
    plan: str

class UsageStats(BaseModel):
    roadmaps_created: int
    projects_accessed: int
    resources_viewed: int
    opportunities_applied: int

# Helper Functions
async def get_user_subscription(user_id: str) -> Optional[UserSubscription]:
    """Get user's current subscription"""
    subscription = await subscriptions_collection.find_one({"user_id": user_id})
    if subscription:
        subscription["_id"] = str(subscription["_id"])
        return UserSubscription(**subscription)
    return None

async def get_user_usage_stats(user_id: str) -> UsageStats:
    """Get user's current usage statistics"""
    # This would integrate with your existing services
    # For now, returning mock data - you'd implement actual counting
    return UsageStats(
        roadmaps_created=5,
        projects_accessed=12,
        resources_viewed=45,
        opportunities_applied=3
    )

async def check_feature_access(user_id: str, feature: str) -> FeatureAccess:
    """Check if user has access to a specific feature"""
    subscription = await get_user_subscription(user_id)
    usage_stats = await get_user_usage_stats(user_id)
    
    if not subscription or subscription.status != "active":
        plan = "free"
    else:
        plan = subscription.plan if subscription.plan in SUBSCRIPTION_PLANS else "free"
    plan_features = SUBSCRIPTION_PLANS[plan]["features"]
    
    # Get current usage based on feature
    usage_mapping = {
        "roadmaps": usage_stats.roadmaps_created,
        "projects": usage_stats.projects_accessed,
        "resources": usage_stats.resources_viewed,
        "opportunities": usage_stats.opportunities_applied
    }
    
    current_usage = usage_mapping.get(feature, 0)
    limit = plan_features.get(feature, 0)
    
    # Check access
    if limit == -1:  # unlimited
        allowed = True
    elif isinstance(limit, bool):  # boolean feature
        allowed = limit
    else:  # numeric limit
        allowed = current_usage < limit
    
    return FeatureAccess(
        feature=feature,
        allowed=allowed,
        current_usage=current_usage,
        limit=limit if limit != -1 else 999999,
        plan=plan
    )

# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "PathWise Subscription Service",
        "version": "1.0.0",
        "docs": "/docs",
        "payment": "paypal_orders_v2",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "pathwise-subscription",
        "payment": "paypal_orders_v2",
        "timestamp": datetime.now().isoformat(),
    }

@app.get("/api/subscription/plans", response_model=List[SubscriptionPlan])
async def get_subscription_plans():
    """Get all available subscription plans"""
    plans = []
    for plan_id, plan_data in SUBSCRIPTION_PLANS.items():
        plans.append(SubscriptionPlan(
            plan_id=plan_id,
            name=plan_data["name"],
            price=plan_data["price"],
            features=plan_data["features"],
            description=plan_data["description"]
        ))
    return plans

@app.get("/api/subscription/user/{user_id}")
async def get_user_subscription_info(user_id: str):
    """Get user's subscription information"""
    subscription = await get_user_subscription(user_id)
    usage_stats = await get_user_usage_stats(user_id)
    
    if not subscription:
        # Create default free subscription
        free_sub = UserSubscription(
            user_id=user_id,
            plan="free",
            status="active",
            start_date=datetime.now(),
            end_date=None,
            stripe_subscription_id=None,
            stripe_customer_id=None,
            trial_end=None
        )
        await subscriptions_collection.insert_one(free_sub.model_dump())
        subscription = free_sub
    
    # If subscription is canceled, show free plan details but keep subscription info
    current_plan = subscription.plan if subscription.status == "active" else "free"
    
    return {
        "subscription": subscription,
        "usage": usage_stats,
        "plan_details": SUBSCRIPTION_PLANS[current_plan]
    }

@app.get("/api/subscription/feature-access/{user_id}/{feature}")
async def check_user_feature_access(user_id: str, feature: str):
    """Check if user has access to a specific feature"""
    access = await check_feature_access(user_id, feature)
    return access

@app.post("/api/subscription/create-order")
async def create_payment_order(request: CreateOrderRequest):
    """Create a PayPal order (client completes payment in PayPal Checkout)."""
    try:
        plan_id = normalize_plan_id(request.plan)
        plan_data = SUBSCRIPTION_PLANS.get(plan_id)
        if not plan_data or plan_id == "free":
            raise HTTPException(status_code=400, detail="Invalid plan")

        amount_str, charge_currency = plan_amount_for_paypal(plan_id)
        if float(amount_str) <= 0:
            raise HTTPException(status_code=400, detail="Invalid plan amount")

        # Missing credentials → mock checkout (same as PAYPAL_MOCK_MODE); no 503
        use_mock = PAYPAL_MOCK_MODE or not paypal_configured()

        if use_mock:
            mock_id = f"MOCK-{secrets.token_hex(10)}"
            return {
                "provider": "paypal",
                "paypal_order_id": mock_id,
                "currency": charge_currency,
                "amount": amount_str,
                "description": f"{plan_data['name']} — monthly",
                "paypal_client_id": PAYPAL_CLIENT_ID or "mock",
                "mock_checkout": True,
            }

        try:
            paypal_order_id = await paypal_create_remote_order(plan_id, request.user_id)
        except HTTPException:
            raise
        except Exception as e:
            # httpx errors, TLS, DNS, PayPal downtime — don't 500 the dashboard in dev
            logger.warning(
                "PayPal remote create-order failed; falling back to mock checkout: %s",
                e,
                exc_info=True,
            )
            mock_id = f"MOCK-{secrets.token_hex(10)}"
            return {
                "provider": "paypal",
                "paypal_order_id": mock_id,
                "currency": charge_currency,
                "amount": amount_str,
                "description": f"{plan_data['name']} — monthly",
                "paypal_client_id": PAYPAL_CLIENT_ID or "mock",
                "mock_checkout": True,
            }

        return {
            "provider": "paypal",
            "paypal_order_id": paypal_order_id,
            "currency": charge_currency,
            "amount": amount_str,
            "description": f"{plan_data['name']} — monthly",
            "paypal_client_id": PAYPAL_CLIENT_ID,
            "mock_checkout": False,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("create-order failed")
        raise HTTPException(status_code=500, detail=f"Error creating order: {str(e)}")


@app.post("/api/subscription/capture-payment")
@app.post("/api/subscription/capture-payment/")
async def capture_payment(req: CapturePaymentRequest):
    """Capture a PayPal order after buyer approves, then activate subscription."""
    plan_id = normalize_plan_id(req.plan)
    if plan_id == "free":
        raise HTTPException(status_code=400, detail="Invalid plan")

    # Orders from our mock create-order always start with MOCK- — capture locally without PayPal API
    mock_capture = req.paypal_order_id.startswith("MOCK-")

    if not mock_capture:
        if not paypal_configured():
            raise HTTPException(
                status_code=503,
                detail="PayPal is not configured for capture. Set PAYPAL_CLIENT_ID and PAYPAL_CLIENT_SECRET.",
            )
        capture_json = await paypal_capture_remote_order(req.paypal_order_id)
        if capture_json.get("status") != "COMPLETED":
            raise HTTPException(
                status_code=400,
                detail=f"Order not completed: {capture_json.get('status')}",
            )
        capture_id = paypal_extract_capture_id(capture_json)
    else:
        capture_id = f"mock_cap_{secrets.token_hex(8)}"

    now = datetime.now()
    sub_doc = {
        "user_id": req.user_id,
        "plan": plan_id,
        "status": "active",
        "start_date": now,
        "end_date": now + timedelta(days=30),
        "stripe_subscription_id": None,
        "stripe_customer_id": None,
        "trial_end": None,
        "paypal_order_id": req.paypal_order_id,
        "paypal_capture_id": capture_id,
    }

    try:
        await subscriptions_collection.update_one(
            {"user_id": req.user_id},
            {"$set": sub_doc},
            upsert=True,
        )
    except Exception as e:
        logger.exception("capture-payment MongoDB update failed")
        raise HTTPException(
            status_code=503,
            detail=f"Database error while activating subscription: {type(e).__name__}: {e}",
        )

    return {
        "success": True,
        "plan": plan_id,
        "message": "Subscription activated",
    }

@app.post("/api/subscription/process-payment")
async def process_payment(request: PaymentRequest):
    """Process payment and activate subscription"""
    try:
        plan_id = normalize_plan_id(request.plan)
        plan = SUBSCRIPTION_PLANS.get(plan_id)
        print(f"Processing payment for user: {request.user_id}, plan: {plan_id}")
        if not plan or plan_id == "free":
            raise HTTPException(status_code=400, detail="Invalid plan")
        
        # Simulate payment processing (mock validation)
        print("Validating payment...")
        payment_success = simulate_payment_processing(request)
        print(f"Payment validation result: {payment_success}")
        
        if not payment_success:
            raise HTTPException(status_code=400, detail="Payment failed. Please check your card details.")
        
        # Generate payment IDs
        payment_id = f"pay_{request.user_id}_{int(datetime.now().timestamp())}"
        order_id = f"order_{request.user_id}_{int(datetime.now().timestamp())}"
        print(f"Generated payment_id: {payment_id}")
        
        # Update user subscription (simplified - no MongoDB dependency)
        subscription_data = {
            "user_id": request.user_id,
            "plan": plan_id,
            "status": "active",
            "start_date": datetime.now().isoformat(),
            "end_date": (datetime.now() + timedelta(days=30)).isoformat(),
            "payment_id": payment_id,
            "order_id": order_id,
            "payment_method": request.payment_method,
            "trial_end": None,
            "is_test_payment": True
        }
        
        print("Payment processed successfully")
        
        return {
            "status": "success",
            "message": "Payment processed and subscription activated",
            "plan": plan_id,
            "payment_id": payment_id,
            "order_id": order_id,
            "subscription": subscription_data,
            "is_test": True
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Payment processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Payment processing error: {str(e)}")

def simulate_payment_processing(request: PaymentRequest) -> bool:
    """Simulate payment processing with basic validation"""
    # Basic card validation
    if len(request.card_number.replace(" ", "")) < 13:
        return False
    
    if len(request.cvv) < 3:
        return False
    
    if len(request.expiry_month) != 2 or len(request.expiry_year) != 2:
        return False
    
    # Check if card is not expired
    current_year = datetime.now().year % 100
    current_month = datetime.now().month
    
    if int(request.expiry_year) < current_year:
        return False
    
    if int(request.expiry_year) == current_year and int(request.expiry_month) < current_month:
        return False
    
    # 95% success rate for demo
    import random
    return random.random() > 0.05

@app.post("/api/subscription/cancel/{user_id}")
async def cancel_subscription(user_id: str):
    """Cancel user's subscription and transition to free plan"""
    try:
        subscription = await get_user_subscription(user_id)
        if not subscription or subscription.status != "active":
            raise HTTPException(status_code=400, detail="No active subscription found")
        
        # Update subscription to canceled and transition to free plan
        await subscriptions_collection.update_one(
            {"user_id": user_id},
            {"$set": {
                "status": "canceled", 
                "end_date": datetime.now(),
                "plan": "free",  # Transition to free plan
                "previous_plan": subscription.plan  # Keep track of previous plan
            }}
        )
        
        return {"message": "Subscription canceled successfully and transitioned to free plan"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error canceling subscription: {str(e)}")

@app.get("/api/subscription/config")
async def get_payment_config():
    """Expose PayPal client id for the JS SDK (no secret)."""
    return {
        "paypal_client_id": PAYPAL_CLIENT_ID if paypal_configured() else None,
        "currency": PAYPAL_CURRENCY,
        "mock_mode": PAYPAL_MOCK_MODE or not paypal_configured(),
    }

if __name__ == "__main__":
    _port = int(os.getenv("PORT", "8012"))
    uvicorn.run(app, host="0.0.0.0", port=_port)
