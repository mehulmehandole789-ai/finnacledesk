"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text (E followed by 3 digits, case-insensitive)
    pattern = re.compile(r'E\d{3}', re.IGNORECASE)
    found_ids = pattern.findall(text)
    
    # Normalize to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is not the asker's own
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            return {
                "title": "Cannot access other employees' data",
                "reason": f"You can only view your own information. Questions about other employees' claims or data cannot be answered here."
            }
    
    # No other employee's ID found, or no IDs at all
    return None
