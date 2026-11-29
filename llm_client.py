"""LLM client wrapper for extracting structured TripQuery filters."""
import os

from dotenv import load_dotenv

from mock_llm import mock_parse_trip_request
from schemas import TripQuery

load_dotenv()


def extract_trip_query(text: str) -> TripQuery:
    """Extract and validate a TripQuery from natural-language text."""
    mode = (os.getenv("LLM_MODE") or "mock").strip().lower()
    if mode != "mock":
        raise RuntimeError(f"Unsupported LLM_MODE: {mode}")

    raw_json = mock_parse_trip_request(text)
    if not raw_json or not raw_json.strip():
        raise ValueError("Empty reply from trip-query parser")

    return TripQuery.model_validate_json(raw_json)
