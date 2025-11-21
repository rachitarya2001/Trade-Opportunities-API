# Trade Opportunities API

FastAPI service that gives you trade analysis for Indian sectors. Ask about a sector, get a detailed report in 30 seconds.

## What It Does

You give it a sector name (like "pharmaceuticals" or "technology"), it:
- Searches for recent market data
- Uses AI to analyze everything
- Gives you a markdown report with opportunities and recommendations

Basically turns 8 hours of research into 30 seconds.

## Setup

### Requirements
- Python 3.8+
- Gemini API key (free from Google)

### Install
```bash
# Make virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

### Config

Create a `.env` file:
```
GEMINI_KEY=your_api_key_here
```

Get the key from https://aistudio.google.com/apikey (takes 2 minutes)

### Run
```bash
uvicorn main:app --reload
```

Open http://localhost:8000/docs

## How to Use

### Option 1: Swagger UI

1. Go to http://localhost:8000/docs
2. Click on `/login`, try it out
3. Use: username `demo`, password `demo123`
4. Copy the token
5. Click the lock icon at top, paste token, authorize
6. Now try `/analyze/{sector}` - put any sector name
7. Execute and get your report

### Option 2: Command Line
```bash
# Login first
curl -X POST "http://localhost:8000/login?username=demo&password=demo123"

# Copy the token, then:
curl -H "Authorization: Bearer YOUR_TOKEN" "http://localhost:8000/analyze/technology"
```

### Option 3: PowerShell
```powershell
# Login
$r = Invoke-WebRequest "http://localhost:8000/login?username=demo&password=demo123" -Method POST
$token = ($r.Content | ConvertFrom-Json).access_token

# Analyze
$headers = @{ "Authorization" = "Bearer $token" }
Invoke-WebRequest "http://localhost:8000/analyze/pharmaceuticals" -Headers $headers

# Download as file
Invoke-WebRequest "http://localhost:8000/analyze/pharmaceuticals/download" -Headers $headers -OutFile "report.md"
```

## Folder Structure
trade-api/
├── main.py                      ← Your complete code
├── requirements.txt             ← Dependencies list
├── README.md                    ← Setup instructions
├── .gitignore                   ← Git ignore file
├── technology_analysis.md       ← Sample output 1
├── agriculture_analysis.md      ← Sample output 2
└── ASSIGNMENT_NOTES.md          ← Optional: your notes

## API Endpoints

**POST /login**  
Get your access token. Use demo/demo123 or guest/guest123.

**GET /analyze/{sector}**  
Returns JSON with the analysis report. Needs auth token.

**GET /analyze/{sector}/download**  
Same as above but downloads as .md file. Needs auth token.

**GET /health**  
Just checks if API is running.

## Sectors You Can Try

- pharmaceuticals
- technology
- agriculture
- manufacturing
- textiles
- automotive
- energy
- healthcare
- finance
- retail
- education
- etc

Really any business sector works.

## Security & Limits

**Authentication**: Need to login first, use the token for everything else.

**Rate Limiting**: 10 requests per hour per user. Prevents spam.

**Input Validation**: Sector names must be 2-50 characters, only letters/numbers/spaces/hyphens allowed.

## Tech Stack

- FastAPI - web framework
- Google Gemini 2.5 - AI for analysis
- DuckDuckGo - web search for current data
- In-memory storage - no database needed

## Sample Output

Check the included files:
- `technology_analysis.md` - tech sector report
- `agriculture_analysis.md` - agriculture sector report

These show what the API generates.

## Project Structure
```
trade-api/
├── main.py                    # all the code
├── requirements.txt           # dependencies
├── .env                      # your API key
├── README.md                 # this file
├── .gitignore               # git ignore rules
├── technology_analysis.md    # sample output
└── agriculture_analysis.md   # sample output
```

## How It Works

1. You login, get a token
2. You request analysis for a sector
3. API checks your token and rate limit
4. API searches web for recent news about that sector
5. Sends search results to Gemini AI
6. AI analyzes and writes formatted report
7. You get the report back

## Demo Credentials

- Username: demo, Password: demo123
- Username: guest, Password: guest123
