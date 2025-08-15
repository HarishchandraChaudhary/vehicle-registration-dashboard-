Backend Developer Internship Assignment
This project is an interactive dashboard designed to analyze vehicle registration data from the Vahan Dashboard, providing key insights from an investor's perspective. The application is built using Python with Streamlit for the UI and leverages public data from the Vahan portal.

Video Walkthrough
A short screen recording (under 5 minutes) explaining the dashboard's features and key insights can be found here:

[Link to YouTube/Drive Video]

Setup Instructions
Follow these steps to set up and run the dashboard locally:

Clone the Repository:

Bash

git clone https://github.com/your-username/vahan-data-dashboard.git
cd vahan-data-dashboard
Create a Virtual Environment (Recommended):

Bash

python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
Install Dependencies:
Install all required Python packages using the requirements.txt file.

Bash

pip install -r requirements.txt
Data Source & Scraping:
The dashboard uses publicly available data from the Vahan Dashboard. The data collection process involved:

Step 1: Describing the method you used to get the data (e.g., manual download, simple script using requests and pandas).

Step 2: Mentioning the time range and specific data points you focused on (e.g., Vehicle type-wise and Manufacturer-wise registration data for 2023-2024).

Step 3: Documenting any preprocessing steps (data_preprocessing.py).

Run the Dashboard:

Bash

streamlit run app.py
(Note: Replace app.py with the name of your main Streamlit application file.)

The application will open in your web browser at http://localhost:8501.

Data Assumptions
All data downloaded from the Vahan portal is assumed to be accurate and complete for the chosen date range.

The raw data, which may contain multiple entries per vehicle, has been aggregated to provide a count of unique registrations.

Quarter-over-Quarter (QoQ) and Year-over-Year (YoY) calculations are based on a fixed calendar year and quarters.

Feature Roadmap
Advanced Filtering: Add more granular filters, such as filtering by state, fuel type, or engine capacity.

Time Series Forecasting: Implement a forecasting model (e.g., ARIMA) to predict future registration trends.

Database Integration: Migrate the data from a flat file (CSV) to a SQL database for more efficient data manipulation and scalability.

User Authentication: Implement a simple login system to protect dashboard access.

Interactive Maps: Display a geographical visualization of vehicle registrations by state or city.