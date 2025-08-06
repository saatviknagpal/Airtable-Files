# Airtable Applicant Management System

A Python-based system for managing applicant data in Airtable with compression, decompression, and shortlisting capabilities.

## Overview

This project provides three main functionalities:

1. **Compress** (`compress.py`) - Compresses applicant data from multiple linked tables into a single JSON field
2. **Decompress** (`decompress.py`) - Expands compressed JSON data back into separate linked tables
3. **Shortlist** (`shortlist.py`) - Automatically evaluates and shortlists candidates based on predefined criteria

## Features

- **Data Compression**: Consolidates applicant information from multiple Airtable tables into a single compressed JSON field
- **Data Decompression**: Restores compressed data back to the original table structure
- **Automated Shortlisting**: Evaluates candidates based on:
  - Experience (≥4 years or Tier-1 company experience)
  - Compensation requirements (≤$100/hr and ≥20 hrs/week availability)
  - Location (must be in allowed countries)
- **Geographic Filtering**: Uses GeoText library for location-based candidate evaluation

## Prerequisites

- Python 3.7+
- Airtable account with API access
- Airtable base with the following tables:
  - Applicants table
  - Personal Details table
  - Work Experience table
  - Salary Preferences table
  - Shortlist table

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd airtable-applicant-management
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   ```
   
   Edit `.env` file with your Airtable credentials:
   ```env
   AIRTABLE_API_KEY=your_airtable_api_key_here
   BASE_ID=your_base_id_here
   APPLICANTS_TABLE=your_applicants_table_id
   PERSONAL_TABLE=your_personal_details_table_id
   WORK_TABLE=your_work_experience_table_id
   SALARY_TABLE=your_salary_preferences_table_id
   SHORTLIST_TABLE=your_shortlist_table_id
   ```

## Usage

### 1. Compress Applicant Data

Compresses applicant information from linked tables into a single JSON field:

```bash
python compress.py
```

This will:
- Fetch applicants with incomplete compressed JSON
- Retrieve linked data from Personal Details, Work Experience, and Salary Preferences tables
- Create a compressed JSON structure and update the Applicants table

### 2. Decompress Applicant Data

Expands compressed JSON data back into separate linked tables:

```bash
python decompress.py
```

This will:
- Find applicants with compressed JSON data
- Extract personal, experience, and salary information
- Create/update records in the respective linked tables

### 3. Shortlist Candidates

Automatically evaluates and shortlists candidates based on predefined criteria:

```bash
python shortlist.py
```

This will:
- Evaluate candidates with compressed JSON data
- Apply filtering criteria (experience, compensation, location)
- Create shortlist records for qualified candidates
- Update applicant status to prevent re-processing

## Data Structure

### Compressed JSON Format

```json
{
  "personal": {
    "name": "John Doe",
    "email": "john@example.com",
    "location": "New York, USA",
    "linkedIn": "linkedin.com/in/johndoe"
  },
  "experience": [
    {
      "company": "Google",
      "title": "Software Engineer",
      "start": "2020-01-01",
      "end": "2023-01-01",
      "technologies": ["Python", "JavaScript", "React"]
    }
  ],
  "salary": {
    "rate": 85,
    "currency": "USD",
    "availability": 30
  }
}
```

## Shortlisting Criteria

Candidates are shortlisted based on the following criteria:

1. **Experience**: ≥4 years total experience OR experience at Tier-1 companies (Google, Meta, OpenAI)
2. **Compensation**: Rate ≤$100/hr AND availability ≥20 hours/week
3. **Location**: Must be located in allowed countries (USA, Canada, UK, Germany, India)

## Environment Variables

| Variable | Description |
|----------|-------------|
| `AIRTABLE_API_KEY` | Your Airtable API key |
| `BASE_ID` | Your Airtable base ID |
| `APPLICANTS_TABLE` | Table ID for applicants |
| `PERSONAL_TABLE` | Table ID for personal details |
| `WORK_TABLE` | Table ID for work experience |
| `SALARY_TABLE` | Table ID for salary preferences |
| `SHORTLIST_TABLE` | Table ID for shortlisted candidates |

## Dependencies

- `requests`: HTTP library for API calls
- `python-dotenv`: Environment variable management
- `geotext`: Geographic text processing for location filtering

## Error Handling

The scripts include comprehensive error handling for:
- API rate limiting
- Network connectivity issues
- Invalid data formats
- Missing required fields

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions, please open an issue on the GitHub repository. 