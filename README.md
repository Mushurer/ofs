
# Organizational Flexibility Score (OFS) Assessment Tool

A web-based assessment tool for measuring organizational flexibility in the context of AI adoption, specifically designed for Zimbabwean financial and fintech institutions.

## Overview

This Flask-based application implements the Organizational Flexibility Score (OFS) model developed by Martin Mushure as part of academic research in Business Marketing Information Systems at the University of Zimbabwe. The tool provides a comprehensive framework for evaluating organizational readiness for AI adoption.

## Features

### Public Features
- **Landing Page:** Comprehensive explanation of the research, OFS model, and academic context
- **12-Item Survey:** Likert-scale questionnaire (5-point scale) organized by 4 key constructs
- **Instant Results:** Immediate OFS calculation with construct-level analysis
- **PDF Reports:** Downloadable comprehensive reports with statistical analysis and visualizations
- **No Registration Required:** Organizations can complete assessments anonymously

### Admin Features
- **Password-Protected Dashboard:** View all survey responses in table format
- **CSV Export:** Download all responses for statistical analysis
- **Detailed Metrics:** Access to individual construct scores and final OFS for each organization

### PDF Report Contents
Each organization receives a detailed, multi-page PDF report including:
- Organization information and unique report ID
- Overall OFS score with percentile ranking
- OFS gauge visualization (color-coded from Low to Excellent)
- Construct-level analysis table with industry comparisons
- Radar chart showing all four construct scores
- Bar chart comparing organization vs industry average
- Statistical analysis (percentile ranking, consistency score, gap analysis)
- Detailed construct explanations
- Personalized recommendations for improvement
- Research methodology and academic background

## The OFS Model

The OFS model measures organizational flexibility across four key constructs:

1. **Process Adaptability (PA):** Ability to modify marketing and operational processes when new technologies are introduced
2. **Decision-Making Agility (DA):** Efficiency in making timely decisions regarding technological changes
3. **Resource Elasticity (RE):** Capacity to reallocate budget, staff, and time to support new AI projects
4. **Structural Adjustability (SA):** Flexibility of internal structure to reorganize for technology adoption

## Technical Stack

- **Backend:** Python Flask
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3, JavaScript
- **Security:** Werkzeug password hashing
- **PDF Generation:** ReportLab
- **Data Visualization:** Matplotlib
- **Statistical Analysis:** NumPy

## Installation

1. Clone this repository or fork on Replit
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Access the application at `http://0.0.0.0:5000`

## Project Structure

```
.
├── app.py                      # Main Flask application
├── templates/                  # HTML templates
│   ├── base.html              # Base template with navigation
│   ├── index.html             # Landing page
│   ├── survey.html            # Survey form
│   ├── results.html           # Individual results page
│   ├── admin_login.html       # Admin authentication
│   └── admin_dashboard.html   # Admin dashboard
├── static/
│   └── style.css              # Styling (blue/white theme)
├── ofs_responses.db           # SQLite database (auto-created)
├── README.md                  # This file
└── requirements.txt           # Python dependencies
```

## Database Schema

### responses table
- Organization information (name, contact, email, phone)
- All 12 individual question responses (pa1-pa3, da1-da3, re1-re3, sa1-sa3)
- Calculated construct scores (PA, DA, RE, SA on 1-5 scale)
- Final OFS score (normalized 0-1 scale)
- Timestamp

### admin_users table
- Username and hashed password

## Admin Access

**Default Credentials:**
- Username: `admin`
- Password: `admin123`

⚠️ **Important:** Change the default password for production use

## Usage for Research

1. **Data Collection:** Share survey link with Zimbabwean financial/fintech institutions
2. **Immediate Feedback:** Organizations receive instant results and comprehensive PDF reports
3. **Data Analysis:** Export CSV data for statistical analysis
4. **Benchmarking:** Compare OFS scores across organizations using percentile rankings
5. **Reporting:** Provide participants with detailed PDF reports including visualizations

## OFS Calculation

The OFS score is calculated as follows:

1. Each construct score is the average of its three questions (1-5 scale)
2. Construct scores are normalized to 0-1 scale: `(score - 1) / 4`
3. Final OFS = Average of all four normalized construct scores
4. Result ranges from 0 (no flexibility) to 1 (maximum flexibility)

## Design Specifications

**Color Theme:**
- Primary Blue: #1976d2
- Secondary Blue: #2196f3
- Background: Blue and white gradient
- Text: Bold black (#000000)
- Accent: Light blue (#e3f2fd, #bbdefb)

**Typography:**
- Bold weight for emphasis and readability
- Segoe UI font family for professional appearance

## Security Notes

- Admin passwords are hashed using Werkzeug's security functions
- Session management via Flask sessions
- Change the `SESSION_SECRET` environment variable in production
- Default admin password should be changed immediately

## Contributing

This is an academic research tool. For questions or contributions, please contact the research team at the University of Zimbabwe.

## License

This project is developed for academic research purposes at the University of Zimbabwe, Department of Business Marketing Information Systems.

## Citation

If you use this tool in your research, please cite:
```
Mushure, M. (2025). Organizational Flexibility Score (OFS) Assessment Tool. 
University of Zimbabwe, Business Marketing Information Systems.
```

## Version History

### v1.1 (October 28, 2025)
- Added comprehensive PDF report generation with statistical analysis
- Implemented radar chart, bar chart, and OFS gauge visualizations
- Created percentile ranking system for industry benchmarking
- Added gap analysis and consistency scoring
- Made organization name and email optional fields

### v1.0 (October 28, 2025)
- Initial release
- Implemented core survey and calculation functionality
- Created admin dashboard with CSV export
- Applied blue/white color scheme

## Support

For technical issues or research inquiries, please contact the University of Zimbabwe Department of Business Marketing Information Systems.
