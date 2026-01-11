import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import db_utils

# --- Configuration & Setup ---
st.set_page_config(page_title="Weekly Meeting Hub", layout="wide")
db_utils.init_db()

# --- Helper Functions ---
def get_upcoming_fridays(months=3):
    """Generate a list of upcoming Fridays for the next N months."""
    fridays = []
    today = datetime.now()
    # Find next Friday
    days_ahead = 4 - today.weekday()
    if days_ahead <= 0: # Target day already happened this week
        days_ahead += 7
    next_friday = today + timedelta(days=days_ahead)
    
    end_date = today + timedelta(days=30*months)
    
    current_date = next_friday
    while current_date <= end_date:
        fridays.append(current_date.strftime("%Y-%m-%d"))
        current_date += timedelta(days=7)
    return fridays

def check_reminders():
    """Simulate automation logic for reminders."""
    logs = []
    today = datetime.now()
    
    # 1. Reminder for tomorrow if today is Thursday
    # For simulation purposes, we check if today is Thursday OR if user simulates it
    is_thursday = today.weekday() == 3
    
    if is_thursday:
        tomorrow = today + timedelta(days=1)
        tomorrow_str = tomorrow.strftime("%Y-%m-%d")
        booking = db_utils.get_booking(tomorrow_str)
        if booking:
            logs.append(f"🔔 [AUTOMATION] Sending reminder for tomorrow's meeting: **{booking[1]}** (Presenter: {booking[0]}).")
        else:
             logs.append(f"ℹ️ [AUTOMATION] Tomorrow is Friday but no meeting is booked.")

    # 2. Vacancy alert for 2 weeks away
    two_weeks_out = today + timedelta(weeks=2)
    # Find the Friday falling around 2 weeks out
    days_ahead = 4 - two_weeks_out.weekday()
    target_friday = two_weeks_out + timedelta(days=days_ahead)
    target_friday_str = target_friday.strftime("%Y-%m-%d")
    
    booking_2w = db_utils.get_booking(target_friday_str)
    if not booking_2w:
         logs.append(f"⚠️ [AUTOMATION] Slot for {target_friday_str} (in 2 weeks) is still OPEN. Sending vacancy alert to group.")
    
    return logs

# --- Sidebar ---
st.sidebar.title("Admin & Settings")

# Alert Section
current_alert = db_utils.get_alert_message()
new_alert = st.sidebar.text_area("Last Minute Changes / Alerts", value=current_alert)
if new_alert != current_alert:
    db_utils.set_alert_message(new_alert)
    st.sidebar.success("Alert updated!")

st.sidebar.markdown("---")
st.sidebar.subheader("Automation Logic")
if st.sidebar.button("Run Automation Check"):
    logs = check_reminders()
    if logs:
        for log in logs:
            st.sidebar.markdown(log)
    else:
        st.sidebar.info("No automated actions triggered today.")

# --- Main Page ---
st.title("📅 Weekly Meeting Hub")
st.markdown("Track and book presentation slots for our weekly Friday meetings.")

# Display Alert if exists
if new_alert:
    st.warning(f"📢 **Admin Note:** {new_alert}")

# Dashboard: Next Presentation
st.header("🚀 Next Presentation")
future_bookings = db_utils.get_all_future_bookings()

if not future_bookings.empty:
    next_booking = future_bookings.iloc[0]
    col1, col2, col3 = st.columns([1, 2, 3])
    with col1:
        st.metric(label="Date", value=next_booking['date'])
    with col2:
        st.subheader(next_booking['topic'])
        st.write(f"**Presenter:** {next_booking['presenter_name']}")
    with col3:
        st.info(f"**Summary:** {next_booking['summary']}")
else:
    st.info("No upcoming presentations booked.")

st.markdown("---")

# Calendar / Booking System
st.header("🗓️ Upcoming Slots")

upcoming_fridays = get_upcoming_fridays()

for date_str in upcoming_fridays:
    booking = db_utils.get_booking(date_str)
    
    with st.container():
        cols = st.columns([1, 1, 4, 1])
        
        # Date Column
        cols[0].write(f"### {date_str}")
        
        if booking:
            # FILLED STATE
            cols[1].markdown("🔴 **FILLED**")
            cols[2].write(f"**{booking[0]}** will present on *{booking[1]}*")
            with cols[3]:
                if st.button("Cancel / Edit", key=f"edit_{date_str}"):
                    # Very simple toggle to "open" mode effectively or we could have a complex edit flow.
                    # For MVP, we allow overwriting via the booking form if we wanted, or just simple delete.
                    # Let's delete to make it Open again.
                    db_utils.delete_booking(date_str)
                    st.rerun()
        else:
            # OPEN STATE
            cols[1].markdown("🟢 **OPEN**")
            cols[2].write("Slot is available.")
            with cols[3]:
                if st.button("Book Slot", key=f"book_{date_str}"):
                    st.session_state[f"booking_open_{date_str}"] = True

        # Booking Form (Conditional)
        if st.session_state.get(f"booking_open_{date_str}", False) and not booking:
            with st.form(key=f"form_{date_str}"):
                st.write(f"Book slot for {date_str}")
                name = st.text_input("Your Name")
                topic = st.text_input("Topic")
                summary = st.text_area("Short Summary")
                submitted = st.form_submit_button("Confirm Booking")
                
                if submitted:
                    if name and topic:
                        db_utils.add_booking(date_str, name, topic, summary)
                        st.session_state[f"booking_open_{date_str}"] = False
                        st.rerun()
                    else:
                        st.error("Please fill in Name and Topic.")
            if st.button("Close", key=f"close_{date_str}"):
                 st.session_state[f"booking_open_{date_str}"] = False
                 st.rerun()
        
        st.divider()
