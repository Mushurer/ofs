# Organizational Flexibility Score (OFS) Assessment Tool

## Project Overview

This is a Flask-based web application designed to measure organizational flexibility for Zimbabwean financial and fintech institutions preparing for AI adoption. The application provides a standardized assessment tool based on academic research.

**Researcher:** Martin Mushure  
**Institution:** University of Zimbabwe  
**Programme:** Business Marketing Information Systems

## Purpose

The OFS assessment helps Zimbabwean fintech and financial firms:
- Assess their internal flexibility and readiness for AI adoption
- Benchmark themselves against industry peers
- Identify specific areas to improve before AI adoption projects
- Contribute to Zimbabwean-contextualized organizational research

## The OFS Model

**Formula:** OFS = (PA + DA + RE + SA) / 4

**Four Key Constructs:**
1. **PA - Process Adaptability:** Ability to modify processes when new technologies are introduced
2. **DA - Decision-Making Agility:** Efficiency in management decision-making for tech changes
3. **RE - Resource Elasticity:** Capacity to reallocate budget, staff, and time for new AI projects
4. **SA - Structural Adjustability:** Flexibility of internal structures to reorganize for tech adoption

**Scoring:** Each construct scored 1-5, normalized to 0-1, resulting in final OFS from 0 (no flexibility) to 1 (maximum flexibility).

## Project Structure

```
.
├── app.py                      # Main Flask application
├── templates/                  # HTML templates
│   ├── base.html              # Base template with navigation
│   ├── index.html             # Landing page with research explanation
│   ├── survey.html            # 12-item Likert survey form
│   ├── results.html           # Individual results page
│   ├── admin_login.html       # Admin authentication
│   └── admin_dashboard.html   # Admin view of all responses
├── static/
│   └── style.css              # Blue/white theme with bold black text
└── ofs_responses.db           # SQLite database (auto-created)
```

## Features

### Public Features
- **Landing Page:** Comprehensive explanation of the research, OFS model, and academic context
- **Survey Form:** 12 Likert-scale questions (5-point scale) organized by 4 constructs
- **Results Page:** Immediate OFS calculation with construct-level analysis and recommendations
- **PDF Report Generation:** Downloadable comprehensive PDF reports with statistical analysis and visualizations
- **No Login Required:** Organizations can complete assessments without creating accounts

### Admin Features
- **Password-Protected Dashboard:** View all survey responses in table format
- **CSV Export:** Download all responses for analysis in Excel/Google Sheets
- **Detailed Metrics:** Access to individual construct scores and final OFS for each organization

### PDF Report Contents
Each organization receives a detailed, multi-page PDF report including:
- **Organization Information:** Company name, contact person, assessment date, unique report ID
- **Overall OFS Score:** Score with percentile ranking and industry average comparison
- **OFS Gauge Visualization:** Color-coded gauge showing flexibility level (Low to Excellent)
- **Construct-Level Analysis Table:** Detailed scores for PA, DA, RE, SA with industry comparisons
- **Radar Chart:** Visual representation of all four construct scores
- **Bar Chart:** Side-by-side comparison of organization vs industry average scores
- **Statistical Analysis:** Percentile ranking, consistency score, gap analysis, benchmark context
- **Construct Explanations:** Detailed descriptions of what each construct measures
- **Personalized Recommendations:** Priority areas for improvement with specific action items
- **Research Context:** Information about the assessment methodology and academic background

## Database Schema

**responses table:**
- Organization information (name, contact, email, phone)
- All 12 individual question responses (pa1-pa3, da1-da3, re1-re3, sa1-sa3)
- Calculated construct scores (PA, DA, RE, SA)
- Final OFS score
- Timestamp

**admin_users table:**
- Username and hashed password
- Default admin credentials: username `admin`, password `admin123`

## Technical Stack

- **Backend:** Python Flask
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3, JavaScript
- **Security:** Werkzeug password hashing
- **Styling:** Custom CSS with blue/white theme and bold black text
- **PDF Generation:** ReportLab
- **Data Visualization:** Matplotlib
- **Statistical Analysis:** NumPy

## Running the Application

The application runs on port 5000 and is configured via the Flask Server workflow.

**Default Admin Access:**
- Username: `admin`
- Password: `admin123`
- ⚠️ Change the default password for production use

## Recent Changes

**October 28, 2025 - PDF Report Feature Added:**
- Implemented comprehensive PDF report generation with statistical analysis
- Added radar chart, bar chart, and OFS gauge visualizations
- Created percentile ranking system comparing organizations to industry benchmarks
- Implemented gap analysis and consistency scoring
- Added download button to results page for PDF reports
- Integrated matplotlib for data visualization in reports
- Updated programme name to "Business Marketing Information Systems"
- Made organization name and email address optional fields

**October 28, 2025 - Initial Release:**
- Initial project creation
- Implemented all 4 routes (landing, survey, results, admin)
- Created comprehensive landing page explaining research and model
- Built 12-item Likert survey with all constructs
- Implemented OFS calculation algorithm
- Added password-protected admin dashboard
- Implemented CSV export functionality
- Applied blue/white color scheme with bold black text throughout

## Design Specifications

**Color Theme:**
- Primary Blue: #1976d2
- Secondary Blue: #2196f3
- Background: Blue and white gradient
- Text: Bold black (#000000)
- Accent: Light blue (#e3f2fd, #bbdefb)

**Typography:**
- All text rendered in bold weight for emphasis and readability
- Segoe UI font family for professional appearance

## Usage for Research

1. **Data Collection:** Share survey link with Zimbabwean financial/fintech institutions
2. **Immediate Feedback:** Organizations receive instant results and can download comprehensive PDF reports
3. **Data Analysis:** Export CSV data for statistical analysis and academic research
4. **Benchmarking:** Compare OFS scores across organizations using percentile rankings
5. **Reporting:** Provide participants with detailed PDF reports including visualizations and recommendations

## Future Enhancements

Potential additions for next phase:
- Data visualization charts for OFS distribution
- Advanced filtering and search in admin dashboard
- Comparative benchmarking reports
- Email notifications for survey participants
- PDF report generation
- Password change functionality for admin

## Contact

For questions about this research or the assessment tool:

**Martin Mushure**  
Business Marketing Information Systems  
University of Zimbabwe
