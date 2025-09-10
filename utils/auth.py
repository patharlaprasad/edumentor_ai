# ---------------- utils/auth.py ----------------
import os
import pandas as pd
import hashlib
import streamlit as st
# Path to users.csv file
USERS_CSV = "data/users.csv"

def load_users() -> pd.DataFrame:
    """Load all registered users from CSV."""
    if os.path.exists(USERS_CSV):
        return pd.read_csv(USERS_CSV)
    else:
        # Return an empty dataframe with required columns
        return pd.DataFrame(columns=["name", "username", "password", "role", "email", "student_id"])

def authenticate(username: str, password: str, df: pd.DataFrame) -> dict:
    """Authenticate user by checking username & password."""
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    user = df[(df["username"] == username) & (df["password"] == hashed_pw)]
    if not user.empty:
        return user.iloc[0].to_dict()  # return user info as dict
    return None

def save_user(name: str, username: str, password: str, role: str, email: str, student_id: str = "") -> None:
    """Save a new user to users.csv."""
    directory = os.path.dirname(USERS_CSV)
    if not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)

    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    new_user = pd.DataFrame([{
        "name": name,
        "username": username,
        "password": hashed_pw,
        "role": role.lower(),
        "email": email,
        "student_id": student_id if role.lower() == "student" else ""
    }])
    df = load_users()
    updated_df = pd.concat([df, new_user], ignore_index=True)
    updated_df.to_csv(USERS_CSV, index=False)

def initialize_session(user: dict) -> None:
    """Initialize Streamlit session state with user info."""
    st.session_state["username"] = user["username"]
    st.session_state["role"] = user["role"]
    st.session_state["name"] = user["name"]
    st.session_state["StudentID"] = user.get("student_id", "")
