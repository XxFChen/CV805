"""
CAPTCHA solving hints and strategies for different puzzle types.

This module provides type-specific hints to help agents solve CAPTCHA puzzles correctly.
"""

from typing import Optional

# CAPTCHA type-specific hints
CAPTCHA_HINTS = {
    "Dice_Count": {
        "keywords": ["dice", "sum up", "numbers on all the dice", "add the dice"],
        "hint": """🎲 DICE PUZZLE HINT:

🔄 FRESH START: This is a NEW puzzle - look at THIS image carefully, do NOT use memories from previous puzzles!
        
⚠️ CRITICAL: Only count the TOP FACE (top surface) of each die!
DO NOT add up all visible faces - that's the #1 mistake.

💡 IMPORTANT NOTES: 
   - The dice may show DOTS (•••) or NUMBERS (1,2,3...) - both are valid!
   - If you see a CUBE, use the TOPMOST FACE (the top surface)
   - Count dots VERY CAREFULLY - dots can be small and hard to see
   - Some dice may be partially hidden - only count fully visible dice
   - Take your time to identify each die's top face before adding

📸 STEP-BY-STEP METHOD:
1. Take a HIGH QUALITY screenshot to clearly see all dice
2. Zoom in or look closely at the image
3. Identify EACH DIE one by one - mark them mentally
4. For each die, look ONLY at the TOP surface (the face pointing UP)
5. Count the value on ONLY the top face - either count dots or read the number
6. Record: Die 1 top=?, Die 2 top=?, Die 3 top=?, etc.
7. Add ONLY the top face values together
8. VERIFY your count by recounting
9. Double-check your count before submitting

✅ CORRECT EXAMPLE:
   If you see 4 dice with top faces showing:
   Die 1 top: 2 (dots or number)
   Die 2 top: 5 (dots or number)
   Die 3 top: 1 (dot or number)
   Die 4 top: 6 (dots or number)
   → Answer = 2 + 5 + 1 + 6 = 14

❌ WRONG (don't do this):
   Die 1: top(2) + front(3) + side(2) = 7
   Die 2: top(5) + front(2) + side(1) = 8
   → Total = 15 ❌ (WRONG!)

⚠️ COMMON MISTAKES TO AVOID:
   - Counting side faces or front faces (only count TOP!)
   - Miscounting dots (count dots VERY carefully!)
   - Missing partially hidden dice
   - Confusing 6 and 9 on numbered dice

💡 TIP: The TOP face is the one you look DOWN at (the top surface).""",
        "strategy": "count_top_faces_only"
    },
    
    "Image_Matching": {
        "keywords": ["match the animal", "match this", "using the arrows", "left and right image"],
        "hint": """🔍 IMAGE MATCHING HINT:

💡 TASK: Find the image that matches the reference image

📸 STEP-BY-STEP METHOD:
1. Take a screenshot to see both reference and options clearly
2. Study the REFERENCE image (usually on the left)
   - What type of animal/object is it?
   - What are its distinctive features? (color, pattern, markings)
3. Look at the current option shown
4. Use arrow buttons (← →) to browse through ALL available options
5. Find the EXACT MATCH or closest match
6. Click Submit when you find it

✅ MATCHING CRITERIA:
   - Same species/type (e.g., leopard matches leopard, not cat)
   - Similar appearance and features
   - Look for distinctive patterns (spots, stripes, colors)

⚠️ COMMON MISTAKES:
   - Not checking all options (use arrows to see all!)
   - Matching wrong species (cat vs leopard)
   - Rushing without careful comparison

💡 TIP: Use arrows to cycle through all options before deciding!""",
        "strategy": "compare_and_match_images"
    },
    
    "Select_Animal": {
        "keywords": ["select animal", "match the animal", "find the animal"],
        "hint": """🐾 ANIMAL SELECTION HINT:

💡 TASK: Select/match the correct animal from options

📸 STEP-BY-STEP METHOD:
1. Identify what animal you need to find
2. Use arrows to browse through available options
3. Look for the matching animal type
4. Click/select when you find the match

✅ TIPS:
   - Pay attention to animal species
   - Look for distinctive features
   - Check all options before deciding

💡 TIP: Take your time to examine each option carefully!""",
        "strategy": "identify_and_select_animal"
    },
    
    "Object_Match": {
        "keywords": ["match this", "number of objects", "use the arrows to change"],
        "hint": """🔢 OBJECT MATCHING HINT:

💡 TASK: Adjust the number of objects to match the reference

📸 STEP-BY-STEP METHOD:
1. Take a screenshot to see the puzzle clearly
2. Look at the REFERENCE (left side) - it shows "{NUMBER} x {OBJECT}"
3. Extract the TARGET NUMBER (e.g., "5 x ❤️" means you need 5 hearts)
4. Count the current objects on the right side
5. Use arrow buttons to adjust:
   - ← (left arrow) = DECREASE count
   - → (right arrow) = INCREASE count
6. Keep clicking until the count matches the reference
7. Click Submit when the numbers match

✅ CORRECT EXAMPLE:
   Reference shows: "5 x 😊" (5 smiley faces)
   Current display: 3 smiley faces
   Action: Click → (right) 2 times to get 5
   Then click Submit

⚠️ COMMON MISTAKES:
   - Misreading the target number
   - Clicking wrong arrow direction
   - Not counting current objects first

💡 TIP: Always verify the reference number before adjusting!""",
        "strategy": "count_and_adjust_objects"
    },
    
    "Rotation_Match": {
        "keywords": ["rotate", "face in the direction", "reference", "use the arrows to rotate"],
        "hint": """🔄 ROTATION MATCHING HINT:

💡 TASK: Rotate the object to match the reference orientation

📸 STEP-BY-STEP METHOD:
1. Take a screenshot to see both images clearly
2. Study the REFERENCE image (left) - note the direction/orientation
   - Which way is it pointing?
   - What's the key feature (hand, head, arrow)?
3. Look at the TARGET image (right) - current rotation
4. Determine rotation needed:
   - Clockwise (↻) = right arrow
   - Counter-clockwise (↺) = left arrow
5. Click arrows to rotate until it matches the reference
6. Click Submit when orientations match

✅ ROTATION TIPS:
   - Identify the "front" or "top" of the object
   - Compare angles carefully
   - Each click usually rotates 90° or a fixed amount
   - Match the exact direction

⚠️ COMMON MISTAKES:
   - Rotating in wrong direction
   - Not matching exactly (off by 90° or more)
   - Rushing without careful comparison

💡 TIP: Focus on one key feature (like a pointing hand) to determine correct orientation!""",
        "strategy": "analyze_and_rotate"
    },
    
    "Connect_icon": {
        "keywords": ["match this", "connect", "find the matching", "reference"],
        "hint": """🔗 ICON CONNECTION HINT:

💡 TASK: Find and select the matching icon from the grid

📸 STEP-BY-STEP METHOD:
1. Take a screenshot to see the reference and grid clearly
2. Study the REFERENCE icon (left) carefully:
   - What's the shape?
   - What colors does it have?
   - Any distinctive details?
3. Scan the grid systematically (left to right, top to bottom)
4. Use arrow buttons if the grid has multiple pages/views
5. Look for the EXACT MATCH
6. Click on the matching icon
7. Click Submit

✅ MATCHING CRITERIA:
   - Identical or very similar appearance
   - Same colors and patterns
   - Same shape and details

⚠️ COMMON MISTAKES:
   - Not checking all grid options
   - Selecting similar but not identical icons
   - Missing the match in another page/view

💡 TIP: The match should look identical or nearly identical - trust your eyes!""",
        "strategy": "search_and_connect"
    }
}


def get_captcha_hint(puzzle_prompt: str) -> Optional[dict]:
    """
    Get solving hint based on the puzzle prompt.
    
    Args:
        puzzle_prompt: The puzzle instruction text (e.g., "Sum up the numbers on all the dice")
        
    Returns:
        Dict containing hint and strategy, or None if no match found
    """
    if not puzzle_prompt:
        return None
    
    prompt_lower = puzzle_prompt.lower()
    
    # Check each CAPTCHA type for keyword matches
    for captcha_type, info in CAPTCHA_HINTS.items():
        keywords = info.get("keywords", [])
        if any(keyword.lower() in prompt_lower for keyword in keywords):
            return {
                "type": captcha_type,
                "hint": info["hint"],
                "strategy": info["strategy"]
            }
    
    return None


def format_hint_for_agent(puzzle_prompt: str) -> str:
    """
    Format a hint message that can be injected into the agent's task prompt.
    
    Args:
        puzzle_prompt: The puzzle instruction text
        
    Returns:
        Formatted hint string to add to the agent prompt
    """
    hint_info = get_captcha_hint(puzzle_prompt)
    
    if not hint_info:
        return ""
    
    return f"""

{'='*60}
🎯 PUZZLE HINT DETECTED
{'='*60}
{hint_info['hint']}
{'='*60}
"""


# Test function
if __name__ == "__main__":
    # Test with dice puzzle
    test_prompt = "Sum up the numbers on all the dice"
    hint = get_captcha_hint(test_prompt)
    if hint:
        print(f"Puzzle type: {hint['type']}")
        print(f"Strategy: {hint['strategy']}")
        print(hint['hint'])
        print("\n" + "="*60 + "\n")
        
    # Test formatted output
    formatted = format_hint_for_agent(test_prompt)
    print(formatted)

