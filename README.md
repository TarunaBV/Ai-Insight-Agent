# AI-Insight-Agent

## AI-Powered CSV Data Analysis Agent

AI-Insight-Agent is an AI-powered data analysis application that allows
users to ask questions about a CSV dataset using natural language.

The system combines:

-   **Google Gemini Flash** for understanding user questions and
    generating business-friendly answers.
-   **Pandas** for performing actual data analysis and calculations.

> **Use Gemini to understand and explain the data, and use Pandas to
> perform the actual calculations.**

------------------------------------------------------------------------

## Features

The agent can:

-   Load a CSV dataset
-   Dynamically detect dataset columns and data types
-   Answer direct questions about the dataset
-   Compare values across groups
-   Find Top N and Bottom N results
-   Filter data
-   Group and aggregate data
-   Calculate sum, mean, count, maximum, and minimum
-   Analyze date and month-based data
-   Answer WHY questions using available data evidence
-   Generate comparison tables and key insights
-   Provide business-friendly answers without exposing internal
    processing

------------------------------------------------------------------------

## Architecture

``` text
                    CSV DATASET
                         │
                         ▼
                    DataLoader
                         │
                         ▼
               Dataset Profile Creation
         Columns • Types • Numeric Columns
             Date Columns • Sample Data
                         │
                         ▼
                 User's Question
                         │
                         ▼
                   Gemini Flash
              Understands Question
                         │
                         ▼
                 Analysis Plan
                         │
                         ▼
                     Pandas
        Filter • Group • Aggregate • Sort
                         │
                         ▼
               Calculated Data Evidence
                         │
                         ▼
                   Gemini Flash
            Generates Final Explanation
                         │
                         ▼
              Business-Friendly Answer
```

------------------------------------------------------------------------

## How It Works

### Step 1: Load the Dataset

The application loads a CSV dataset using Pandas.

It dynamically identifies:

-   Column names
-   Data types
-   Numeric columns
-   Date columns
-   Total number of rows
-   Sample records

This allows the system to work with different CSV datasets without
hardcoding specific column names.

### Step 2: Create a Dataset Profile

A compact profile of the dataset is created and provided to the AI
model.

For example:

``` text
Columns:
- date
- region
- product
- category
- units_sold
- revenue

Numeric Columns:
- units_sold
- revenue

Date Columns:
- date
```

The entire dataset does not need to be sent to the LLM during question
understanding.

### Step 3: Understand the User's Question

The user can ask a question such as:

``` text
Compare the revenue of each category.
```

Gemini Flash understands the question and creates an internal analysis
plan.

For example, the plan identifies:

``` text
Group By: category
Metric: revenue
Aggregation: sum
```

This plan is used internally and is not shown to the user.

### Step 4: Analyze Data Using Pandas

Pandas performs the actual calculations on the CSV dataset.

Supported operations include:

#### Filtering

-   Equals
-   Contains
-   Greater than
-   Less than
-   Greater than or equal to
-   Less than or equal to

#### Aggregation

-   Sum
-   Mean
-   Count
-   Maximum
-   Minimum

#### Other Operations

-   Grouping
-   Sorting
-   Top N
-   Bottom N
-   Date-based analysis
-   Month-based analysis

The calculations are performed on the actual dataset instead of asking
the LLM to calculate numerical results.

### Step 5: Generate Calculated Evidence

After the Pandas analysis is complete, the relevant calculated result is
used as evidence.

For example:

``` text
Category       Revenue
Electronics    472600
Accessories     68400
```

Only the relevant result is passed to Gemini for the final explanation.

### Step 6: Generate the Final Answer

Gemini converts the calculated evidence into a business-friendly answer.

**Question:**

> Compare the revenue of each category.

**Output:**

  Category        Revenue
  ------------- ---------
  Electronics     472,600
  Accessories      68,400

### Key Insight

Electronics generated the highest revenue at 472,600, significantly
outperforming Accessories.

The user sees the answer and insights without seeing internal JSON,
Pandas operations, or implementation details.

------------------------------------------------------------------------

## Project Structure

``` text
Ai-Insight-Agent/
│
├── app.py
├── requirements.txt
├── .env
├── README.md
│
├── data/
│   └── dataset.csv
│
├── agent/
│   ├── __init__.py
│   └── insight_agent.py
│
├── tools/
│   ├── __init__.py
│   └── pandas_tools.py
│
└── utils/
    ├── __init__.py
    └── data_loader.py
```

------------------------------------------------------------------------

## Technologies Used

-   Python
-   Pandas
-   Google Gemini Flash
-   Google GenAI SDK
-   python-dotenv

------------------------------------------------------------------------

## Why Gemini Flash?

Gemini Flash is used for:

-   Understanding natural-language questions
-   Identifying the type of analysis required
-   Creating an analysis plan
-   Converting calculated results into business-friendly answers

It was chosen because it provides a good balance between:

-   Speed
-   Cost
-   Natural-language understanding
-   Response quality

Gemini is mainly responsible for **understanding and explanation**, not
for performing the main numerical calculations.

------------------------------------------------------------------------

## Why Pandas?

Pandas is responsible for performing the actual dataset operations.

It is used for:

``` text
Filter → Group → Aggregate → Sort → Limit
```

Pandas was selected because it:

-   Works efficiently with CSV datasets
-   Performs deterministic calculations
-   Supports filtering and aggregation
-   Supports grouping and sorting
-   Reduces the risk of LLM-generated numerical errors

The LLM interprets the question, while Pandas calculates the result from
the actual data.

------------------------------------------------------------------------

## Installation

### 1. Clone the Repository

``` bash
git clone <your-repository-url>
cd Ai-Insight-Agent
```

### 2. Create a Virtual Environment

#### Windows

``` bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

``` bash
pip install -r requirements.txt
```

------------------------------------------------------------------------

## Requirements

The `requirements.txt` file should contain:

``` text
pandas
python-dotenv
google-genai
```

------------------------------------------------------------------------

## Environment Setup

Create a `.env` file in the project root:

``` env
GEMINI_API_KEY=your_gemini_api_key_here
```

Do not upload your actual API key to GitHub.

Add the following to `.gitignore`:

``` text
.env
venv/
__pycache__/
```

------------------------------------------------------------------------

## Dataset Setup

Place the CSV file inside:

``` text
data/dataset.csv
```

To analyze another dataset, replace the existing `dataset.csv` file with
a new CSV dataset.

The system dynamically reads the dataset structure and creates a profile
using the available columns and data types.

------------------------------------------------------------------------

## Running the Application

Run the application using:

``` bash
python app.py
```

Example:

``` text
=================================================================
                 INSIGHTAGENT
              AI DATA ANALYST
=================================================================

Loading dataset...

Dataset loaded successfully!

Ask a question (type 'exit' to quit):
>
```

To exit the application:

``` text
exit
```

------------------------------------------------------------------------

## Example Questions

### Direct Questions

``` text
Which region generated the highest revenue?
```

``` text
What is the total revenue?
```

``` text
What is the average number of customers?
```

### Top / Bottom Questions

``` text
Give me the top 3 revenue-generating dates in January.
```

``` text
Show the top 5 products by revenue.
```

``` text
Show the bottom 3 categories by revenue.
```

### Comparison Questions

``` text
Compare the revenue of all regions.
```

``` text
Compare the revenue of each category.
```

``` text
Compare the average actual delivery time across different traffic levels.
```

For comparison questions, the agent generates a table and a short key
insight.

### WHY Questions

``` text
Why did South generate the highest revenue?
```

``` text
Why do late deliveries have a higher actual delivery time compared to non-late deliveries?
```

For WHY questions, the agent explains observed patterns using the
available calculated data.

The system is designed not to invent unsupported causes. For example, it
does not claim that a region performed better because of marketing or
customer preference unless the available dataset evidence supports that
conclusion.

### Trend Questions

``` text
What is the revenue trend over time?
```

``` text
Is revenue increasing or decreasing?
```

``` text
Show the monthly revenue trend.
```

When appropriate, available date columns can be used to analyze data
chronologically.

------------------------------------------------------------------------

## Key Design Approach

The project uses a two-stage approach.

### Stage 1: Question Understanding

``` text
User Question
      ↓
Gemini Flash
      ↓
Analysis Plan
```

Gemini analyzes the user's question and determines the required dataset
operations.

### Stage 2: Data Analysis and Interpretation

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

Pandas performs the calculations, and Gemini explains the result.

This separates:

``` text
Natural Language Understanding
            +
Business Explanation
            FROM
Actual Data Calculation
```

------------------------------------------------------------------------

## Tradeoffs and Design Decisions

### 1. Two API Calls vs One API Call

The system uses two LLM interactions:

1.  Understand the question and generate an analysis plan.
2.  Interpret the calculated evidence and generate the final answer.

**Advantages:**

-   Clear separation of responsibilities
-   More reliable numerical analysis
-   Easier to debug
-   Works with different datasets
-   Only relevant calculated evidence is sent for final interpretation

**Disadvantages:**

-   Two API calls are required per question
-   Slightly higher latency
-   More API token usage than a single-call approach

The two-stage approach was selected to improve reliability and maintain
a clear separation between language understanding and numerical
analysis.

### 2. LLM vs Pandas for Calculations

An LLM is good at understanding natural language, but the core numerical
calculations should be performed directly on the dataset.

Using Pandas provides:

-   Deterministic calculations
-   Actual filtering of dataset rows
-   Reliable aggregation
-   Better control over sorting and limits

Therefore:

``` text
Gemini → Understand
Pandas → Calculate
Gemini → Explain
```

### 3. Full Dataset vs Relevant Evidence

Sending the complete dataset to the LLM for every question can increase
token usage, especially for large datasets.

Instead, the project follows:

``` text
Full Dataset
     ↓
Pandas Analysis
     ↓
Relevant Calculated Evidence
     ↓
Gemini
     ↓
Final Answer
```

This reduces unnecessary data sent to the model and keeps the final
answer focused on relevant evidence.

------------------------------------------------------------------------

## Limitations

The current version is designed as a lightweight CSV data analysis
agent.

Current limitations include:

-   Complex multi-step questions may require additional analysis logic
-   Supported operations are currently limited to common business
    analysis tasks
-   Very large datasets may require additional optimization
-   Analysis quality depends partly on the LLM correctly understanding
    the question
-   Advanced statistical analysis and visualizations are not currently
    implemented

------------------------------------------------------------------------

## Future Improvements

Possible future improvements include:

-   Support for multiple CSV datasets
-   Automatic chart generation
-   Streamlit or web dashboard
-   Follow-up questions and conversation memory
-   More advanced statistical analysis
-   More complex multi-step analysis
-   SQL database support
-   Downloadable reports

------------------------------------------------------------------------

## Conclusion

AI-Insight-Agent combines AI-based natural-language understanding with
deterministic CSV data analysis.

The system follows a simple principle:

> **Gemini understands the question. Pandas analyzes the data. Gemini
> explains the result.**

This approach helps generate business-friendly answers while keeping the
core calculations grounded in the actual CSV dataset.
