# Weekly Meeting Hub

A simple interactive web application to track weekly presentation slots.

## Setup

1.  **Install Python**: Ensure you have Python installed (3.8+).
2.  **Install Dependencies**:
    Open a terminal in this directory and run:
    ```bash
    pip install -r requirements.txt
    ```

## Running the App

1.  Run the Streamlit application:
    ```bash
    streamlit run app.py
    ```
2.  The app should automatically open in your web browser (usually at `http://localhost:8501`).

## Features

-   **Dashboard**: Shows the very next scheduled presentation.
-   **Calendar**: Lists upcoming Fridays for the next 3 months.
-   **Booking**: Book open slots with Name, Topic, and Summary.
-   **Admin Alerts**: Add "Last Minute Changes" via the sidebar.
-   **Automation**: Checks for reminders (Thursday) and vacancies (2 weeks out).
    - *Tip*: You can manually trigger the check in the Sidebar > Automation Logic.

## Data Persistence

Data is stored in a local SQLite database file `meeting_hub.db` which is created automatically on the first run.
