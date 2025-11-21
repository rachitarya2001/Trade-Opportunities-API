from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.responses import Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
from dotenv import load_dotenv
import google.generativeai as genai
from duckduckgo_search import DDGS
from datetime import datetime, timedelta
from collections import defaultdict
import re

# Load environment variables
load_dotenv()

# Configure Gemini
GEMINI_KEY = os.getenv("GEMINI_KEY")
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

# Security scheme for Swagger Authorize button
security = HTTPBearer()

app = FastAPI(
    title="Trade Opportunities API",
    description="API for analyzing trade opportunities in Indian sectors using AI",
    version="1.0.0"
)

# Simple user database (in-memory)
users_db = {
    "demo": "demo123",
    "guest": "guest123"
}

# Simple token storage (in-memory)
active_tokens = {}

# Rate limiting storage (in-memory)
request_history = defaultdict(list)

# Rate limit settings
RATE_LIMIT_REQUESTS = 10
RATE_LIMIT_WINDOW = 3600  # seconds (1 hour)


def check_rate_limit(username: str):
    """Check if user has exceeded rate limit"""
    now = datetime.now()
    cutoff_time = now - timedelta(seconds=RATE_LIMIT_WINDOW)
    
    # Remove old requests
    request_history[username] = [
        req_time for req_time in request_history[username]
        if req_time > cutoff_time
    ]
    
    # Check limit
    if len(request_history[username]) >= RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Maximum {RATE_LIMIT_REQUESTS} requests per hour."
        )
    
    # Add current request
    request_history[username].append(now)
    print(f"User '{username}' has made {len(request_history[username])} requests in the last hour")


def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Check if user has valid token - works with Swagger Authorize button"""
    token = credentials.credentials
    
    if token not in active_tokens:
        raise HTTPException(
            status_code=401, 
            detail="Invalid or expired token"
        )
    
    return active_tokens[token]


def search_market_data(sector: str):
    """Search for current market data about a sector"""
    try:
        ddgs = DDGS()
        query = f"{sector} sector India trade market opportunities 2024"
        results = ddgs.text(query, max_results=5)
        
        # Format results
        search_text = ""
        for i, result in enumerate(results, 1):
            search_text += f"\n{i}. {result.get('title', '')}\n"
            search_text += f"{result.get('body', '')}\n"
        
        return search_text
    except Exception as e:
        print(f"Search error: {e}")
        return "No recent data found."


def perform_analysis(sector: str, username: str):
    """
    Shared analysis logic - validates input, checks rate limit, 
    searches web, and generates AI report
    
    Returns: (cleaned_sector_name, ai_generated_report)
    """
    # Input validation
    sector = sector.strip().lower()
    
    if not sector or len(sector) < 2:
        raise HTTPException(status_code=400, detail="Sector name too short")
    
    if len(sector) > 50:
        raise HTTPException(status_code=400, detail="Sector name too long (max 50 characters)")
    
    if not re.match(r'^[a-zA-Z0-9\s-]+$', sector):
        raise HTTPException(
            status_code=400, 
            detail="Invalid sector name. Only letters, numbers, spaces, and hyphens allowed"
        )
    
    # Check rate limit
    check_rate_limit(username)
    
    print(f"User '{username}' analyzing sector: {sector}")
    
    # Step 1: Search for current market data
    print("Searching for market data...")
    market_data = search_market_data(sector)
    
    # Step 2: Create analysis prompt
    prompt = f"""Analyze the {sector} sector in India and provide trade opportunities.

**Current Market Data:**
{market_data}

Based on the above data and your knowledge, create a comprehensive report with:

# {sector.title()} Sector - Trade Opportunities Analysis

## Market Overview
Current state, size, growth trends

## Export Opportunities
Products/services with export potential and target markets

## Import Opportunities
Products in demand and potential suppliers

## Key Recommendations
Actionable strategies for businesses

Keep the report clear, specific, and under 600 words."""
    
    # Step 3: Generate AI analysis
    print("Generating AI analysis...")
    response = model.generate_content(prompt)
    print("Analysis complete")
    
    return sector, response.text


# Api EndPoints

@app.get("/")
def home():
    """Home endpoint - API information"""
    return {
        "status": "running",
        "message": "Trade API is working",
        "auth_required": True,
        "rate_limit": f"{RATE_LIMIT_REQUESTS} requests per hour",
        "documentation": "/docs"
    }


@app.get("/health")
def health():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/login")
def login(username: str, password: str):
    """
    Login endpoint - returns access token
    
    Use demo credentials:
    - username: demo, password: demo123
    - username: guest, password: guest123
    """
    # Check credentials
    if username not in users_db or users_db[username] != password:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Generate token
    import secrets
    token = f"{username}_{secrets.token_hex(16)}"
    
    # Store token
    active_tokens[token] = username
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "message": "Login successful"
    }


@app.get("/analyze/{sector}")
def analyze_sector(
    sector: str, 
    username: str = Depends(verify_token)
):
    """
    Analyze sector and return JSON response
    
    - Requires authentication (use Authorize button)
    - Subject to rate limiting (10 requests/hour)
    - Returns comprehensive market analysis
    """
    try:
        sector_clean, report = perform_analysis(sector, username)
        
        return {
            "sector": sector_clean,
            "report": report
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error occurred: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/analyze/{sector}/download")
def analyze_and_download(
    sector: str, 
    username: str = Depends(verify_token)
):
    """
    Analyze sector and return as downloadable markdown file
    
    - Requires authentication (use Authorize button)
    - Subject to rate limiting (10 requests/hour)
    - Downloads as .md file
    """
    try:
        sector_clean, report = perform_analysis(sector, username)
        
        return Response(
            content=report,
            media_type="text/markdown",
            headers={
                "Content-Disposition": f"attachment; filename={sector_clean}_analysis.md"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error occurred: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")