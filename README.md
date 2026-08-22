# InsightAgent

## AI-Powered CSV Data Analyst

InsightAgent is a Streamlit-based AI data analysis application that
allows users to upload any CSV dataset and ask business questions using
natural language.

The application combines:

-   **Gemini Flash** for understanding questions and generating
    business-friendly explanations.
-   **Pandas** for performing the actual filtering, grouping,
    aggregation, sorting, and calculations.
-   **Streamlit** for the interactive web interface.

> **Gemini understands the question. Pandas analyzes the data. Gemini
> explains the result.**

------------------------------------------------------------------------

## Architecture

``` text
                         USER
                          │
                          ▼
                   STREAMLIT WEB UI
                          │
              Upload CSV + Ask Question
                          │
                          ▼
                     DATA LOADING
                          │
                          ▼
                  DATASET PREPARATION
          Detect Date Columns + Create Profile
                          │
                          ▼
                     INSIGHTAGENT
                          │
                          ▼
                    GEMINI FLASH
             Understands User Question
                          │
                          ▼
                    ANALYSIS PLAN
                          │
                          ▼
                       PANDAS
        Filter • Group • Aggregate • Sort • Limit
                          │
                          ▼
               CALCULATED DATA EVIDENCE
                          │
                          ▼
                    GEMINI FLASH
              Interprets Calculated Evidence
                          │
                          ▼
                BUSINESS-FRIENDLY ANSWER
                          │
                          ▼
                  DISPLAYED IN STREAMLIT
```

------------------------------------------------------------------------

## Features

-   Upload a CSV dataset through the web interface
-   Works with different CSV datasets without hardcoding column names
-   Displays dataset row and column counts
-   Provides a dataset preview
-   Dynamically creates a dataset profile
-   Supports direct business questions
-   Supports comparison questions with Markdown tables
-   Supports Top N and Bottom N questions
-   Supports filtering, grouping, aggregation, sorting, and limits
-   Supports date and month-based analysis
-   Supports WHY questions using calculated data evidence
-   Generates concise, business-friendly answers

------------------------------------------------------------------------

## Project Structure

``` text
Ai-Insight-Agent/
│
├── streamlit_app.py
├── app.py
├── config.py
├── requirements.txt
├── .env
├── README.md
│
├── agent/
│   ├── __init__.py
│   └── insight_agent.py
│
└── tools/
    ├── __init__.py
    └── pandas_tools.py
```

`app.py` can remain as the terminal version, while `streamlit_app.py`
provides the web interface.

------------------------------------------------------------------------

# Setup Instructions

## 1. Clone the Repository

``` bash
git clone <your-repository-url>
cd Ai-Insight-Agent
```

------------------------------------------------------------------------

## 2. Create a Virtual Environment

### Windows

``` bash
python -m venv venv
venv\Scripts\activate
```

After activation, the terminal should show:

``` text
(venv)
```

------------------------------------------------------------------------

## 3. Install Dependencies

Install the required packages:

``` bash
pip install streamlit pandas python-dotenv google-genai
```

Or use:

``` bash
pip install -r requirements.txt
```

Example `requirements.txt`:

``` text
streamlit
pandas
python-dotenv
google-genai
```

------------------------------------------------------------------------

## 4. Configure the Gemini API Key

Create a `.env` file in the project root:

``` env
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual Gemini API key.

Do not upload the `.env` file to GitHub.

Add the following to `.gitignore`:

``` text
.env
venv/
__pycache__/
```

------------------------------------------------------------------------

## 5. Run the Streamlit Application

From the project root, run:

``` bash
streamlit run streamlit_app.py
```

Streamlit will start the application and open it in your browser.

------------------------------------------------------------------------

# How to Use the Agent

## Step 1: Upload a CSV File

Use the sidebar to upload any CSV dataset.

The application loads the dataset using Pandas and displays:

-   Total rows
-   Total columns
-   A preview of the dataset

The application also checks likely date or timestamp columns and
converts valid date values when appropriate.

------------------------------------------------------------------------

## Step 2: Create a Dataset Profile

After the CSV is loaded, the application creates a compact dataset
profile containing:

-   Column names
-   Data types
-   Numeric columns
-   Date columns
-   Total rows
-   Sample records

This profile is provided to the agent so it can understand the structure
of the uploaded dataset.

------------------------------------------------------------------------

## Step 3: Ask a Question

Enter a business question in the application.

Examples:

``` text
Which city generated the highest total order value?
```

``` text
Compare the average actual delivery time across different traffic levels.
```

``` text
Show the top 5 products by revenue.
```

``` text
Why does the region with the highest revenue outperform the other regions?
```

------------------------------------------------------------------------

## Step 4: Question Understanding

Gemini Flash analyzes the user's question and determines the required
analysis.

For example:

``` text
Compare the revenue of all regions.
```

The agent identifies the required operation internally, such as:

``` text
Group By → Region
Metric → Revenue
Aggregation → Sum
```

The internal analysis plan is not shown to the user.

------------------------------------------------------------------------

## Step 5: Data Analysis

Pandas performs the actual calculations on the uploaded dataset.

Supported operations include:

``` text
Filter
Group
Aggregate
Sort
Limit
```

Supported aggregations include:

-   Sum
-   Mean
-   Count
-   Maximum
-   Minimum

This keeps the numerical results grounded in the actual dataset.

------------------------------------------------------------------------

## Step 6: Evidence-Based Answer Generation

The calculated result is passed to Gemini Flash as dataset evidence.

Gemini generates the final answer according to the question type.

### Direct Question

``` text
Which city generated the highest total order value?
```

The agent provides the city and calculated value.

### Comparison Question

``` text
Compare the average actual delivery time across different traffic levels.
```

The agent generates a clean comparison table and a short key insight.

### WHY Question

``` text
Why does the region with the highest revenue outperform the other regions?
```

The agent compares relevant groups and explains observed contributors
using available numerical evidence.

The system is instructed not to invent unsupported causes.

------------------------------------------------------------------------

# End-to-End Workflow

``` text
Start Streamlit Application
          ↓
Upload CSV Dataset
          ↓
Load Dataset with Pandas
          ↓
Prepare Dataset and Detect Date Columns
          ↓
Create Dataset Profile
          ↓
Create InsightAgent
          ↓
User Asks Question
          ↓
Gemini Understands Question
          ↓
Generate Analysis Plan
          ↓
Pandas Performs Actual Calculations
          ↓
Generate Calculated Evidence
          ↓
Gemini Interprets Evidence
          ↓
Business-Friendly Answer
          ↓
Display Result in Streamlit
```

------------------------------------------------------------------------

## Technology Stack

  Technology         Purpose
  ------------------ ------------------------------------------------------
  Python             Core application language
  Streamlit          Interactive web interface
  Pandas             CSV processing and deterministic data analysis
  Gemini Flash       Natural-language understanding and answer generation
  Google GenAI SDK   Gemini API integration
  python-dotenv      Environment variable and API key loading

------------------------------------------------------------------------

## Design Approach

The application follows a two-stage AI approach:

### Stage 1: Understand

``` text
User Question
      ↓
Gemini Flash
      ↓
Analysis Plan
```

### Stage 2: Calculate and Explain

``` text
Analysis Plan
      ↓
Pandas
      ↓
Calculated Evidence
      ↓
Gemini Flash
      ↓
Final Answer
```

This separates natural-language reasoning from numerical computation.

Pandas performs the actual calculations, while Gemini is used to
understand what needs to be analyzed and explain the calculated result
clearly.

------------------------------------------------------------------------

## Run Example

``` text
1. Start the application:
   streamlit run streamlit_app.py

2. Upload a CSV file.

3. Ask:
   Compare the revenue of all regions.

4. Click Analyze.

5. View the business-friendly answer in the browser.
```

------------------------------------------------------------------------

## Security Note

Keep your Gemini API key inside `.env`.

Never commit:

``` text
.env
```

to a public repository.
