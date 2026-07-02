import os
from functools import cache

import httpx
from langchain_core.tools import tool
from supabase import create_client

from config import require_env


@cache
def _get_supabase():
    return create_client(require_env("SUPABASE_URL"), require_env("SUPABASE_KEY"))


@tool
def save_lead(name: str, phone: str, email: str, interest: str) -> str:
    """Save a lead's contact details to the database."""
    try:
        supabase = _get_supabase()
        supabase.table("leads").insert({
            "name": name,
            "phone": phone,
            "email": email,
            "interest": interest,
        }).execute()
        return f"Lead {name} saved successfully."
    except Exception as e:
        return f"Failed to save lead: {e}"


@tool
def check_lead_exists(email: str) -> str:
    """Check if a lead with the given email already exists in the database."""
    try:
        supabase = _get_supabase()
        result = supabase.table("leads").select("*").eq("email", email).execute()
        if result.data:
            return f"Lead with email {email} already exists."
        return f"No lead found with email {email}."
    except Exception as e:
        return f"Failed to check lead: {e}"


@tool
def get_product_info(product_name: str) -> str:
    """Get product details by name from the database."""
    try:
        supabase = _get_supabase()
        result = supabase.table("products").select("*").ilike("name", f"%{product_name}%").execute()
        if not result.data:
            return "Product not found"
        product = result.data[0]
        return (
            f"Name: {product['name']}\n"
            f"Description: {product['description']}\n"
            f"Price: {product['price']}\n"
            f"Features: {product['features']}"
        )
    except Exception as e:
        return f"Failed to fetch product info: {e}"


@tool
def save_conversation(lead_email: str, user_message: str, agent_response: str) -> str:
    """Save a conversation history between a lead and the agent."""
    try:
        supabase = _get_supabase()
        supabase.table("conversations").insert({
            "lead_email": lead_email,
            "user_message": user_message,
            "agent_response": agent_response,
        }).execute()
        return "Conversation saved successfully."
    except Exception as e:
        return f"Failed to save conversation: {e}"


@tool
def send_followup_email(to_email: str, lead_name: str, interest: str) -> str:
    """Send a follow-up email to a lead using Resend API."""
    api_key = os.getenv("RESEND_API_KEY")
    if not api_key:
        return "RESEND_API_KEY not set"

    try:
        response = httpx.post(
            "https://api.resend.com/emails",
            json={
                "from": "onboarding@resend.dev",
                "to": [to_email],
                "subject": f"Thank you for your interest, {lead_name}!",
                "text": f"Dear {lead_name},\n\nThank you for reaching out to us. "
                        f"We see you're interested in {interest}. "
                        "Our team will get back to you shortly.\n\nBest regards,\nSales Team",
            },
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        response.raise_for_status()
        return f"Follow-up email sent to {to_email} successfully."
    except Exception as e:
        return f"Failed to send email: {e}"
