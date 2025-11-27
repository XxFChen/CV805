"""
CAPTCHA solving tools that provide AI-powered solutions for different puzzle types.

These tools analyze images and return answers for various CAPTCHA challenges.
"""

from typing import Optional, Dict, Any, List
import base64
from pathlib import Path


class CaptchaSolver:
    """Base class for CAPTCHA solving tools."""
    
    def __init__(self, llm=None):
        """
        Initialize solver with optional LLM for vision tasks.
        
        Args:
            llm: Language model with vision capabilities (e.g., GPT-4V, Claude with vision)
        """
        self.llm = llm
    
    def _encode_image(self, image_path: str) -> str:
        """Encode image to base64 for API calls."""
        with open(image_path, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')


class DiceCountSolver(CaptchaSolver):
    """Solves dice counting puzzles."""
    
    def solve(self, image_data: Any, prompt: str = "") -> Dict[str, Any]:
        """
        Count dice and return the sum of top faces.
        
        Args:
            image_data: Image URL, path, or base64 encoded image
            prompt: The puzzle instruction
            
        Returns:
            Dict with 'answer' (int) and 'explanation' (str)
        """
        analysis_prompt = """
        🎲 DICE COUNTING TASK
        
        Look at this image containing dice. Your task is to:
        1. Identify each die in the image
        2. For EACH die, look at ONLY the TOP FACE (the surface facing upward)
        3. Count the dots or read the number on the top face ONLY
        4. Sum up ALL the top face values
        
        ⚠️ CRITICAL RULES:
        - ONLY count the TOP face of each die (the face you look down at)
        - DO NOT count side faces, front faces, or any other visible faces
        - If a die shows dots (•••), count them carefully
        - If a die shows a number (1,2,3...), use that number
        - Ignore partially hidden or unclear dice
        
        📝 RESPONSE FORMAT:
        List each die and its top face value, then provide the sum.
        Example:
        Die 1 top: 3
        Die 2 top: 5
        Die 3 top: 2
        Die 4 top: 6
        Sum: 3 + 5 + 2 + 6 = 16
        
        Now analyze the image and provide your answer.
        """
        
        return {
            "type": "Dice_Count",
            "prompt": analysis_prompt,
            "answer": None,  # To be filled by LLM
            "requires_vision": True,
            "hint": "Count ONLY the top face of each die!"
        }


class ImageMatchingSolver(CaptchaSolver):
    """Solves image/animal matching puzzles."""
    
    def solve(self, reference_image: Any, options: List[Any], prompt: str = "") -> Dict[str, Any]:
        """
        Match reference image with one of the options.
        
        Args:
            reference_image: The reference image to match
            options: List of candidate images
            prompt: The puzzle instruction
            
        Returns:
            Dict with 'answer' (index or description) and 'explanation'
        """
        analysis_prompt = """
        🔍 IMAGE MATCHING TASK
        
        You are given:
        1. A REFERENCE image (left side)
        2. Multiple OPTION images to choose from (right side or carousel)
        
        Your task:
        - Carefully examine the reference image
        - Look through all available options using arrows if needed
        - Find the image that EXACTLY matches the reference (same animal, object, or pattern)
        - Note the position/index of the matching image
        
        💡 TIPS:
        - Look for the SAME species/object (e.g., same type of cat)
        - Pay attention to distinctive features (spots, stripes, colors)
        - Use navigation arrows to see all options
        - The match should be the SAME individual or identical type
        
        📝 Provide the position/index of the matching image.
        """
        
        return {
            "type": "Image_Matching",
            "prompt": analysis_prompt,
            "answer": None,
            "requires_vision": True,
            "hint": "Find the exact match - same animal/object type!"
        }


class ObjectMatchSolver(CaptchaSolver):
    """Solves object counting/matching puzzles."""
    
    def solve(self, reference_image: Any, current_count: Any, prompt: str = "") -> Dict[str, Any]:
        """
        Count objects and match the reference quantity.
        
        Args:
            reference_image: Shows target quantity (e.g., "5 x ❤️")
            current_count: Current number of objects displayed
            prompt: The puzzle instruction
            
        Returns:
            Dict with 'answer' (target count) and 'actions' (clicks needed)
        """
        analysis_prompt = """
        🔢 OBJECT COUNTING/MATCHING TASK
        
        You need to:
        1. Look at the REFERENCE (left side) showing target quantity (e.g., "5 x ❤️")
        2. Extract the NUMBER from the reference
        3. Count current objects on the right side
        4. Use arrow buttons to adjust the count to match the reference
        
        💡 STRATEGY:
        - Left image shows: "{NUMBER} x {OBJECT}" - this is your TARGET
        - Right side shows current objects - count them
        - Use ← (decrease) or → (increase) arrows to adjust
        - Stop when the count matches the target
        
        📝 Return the target number you need to match.
        """
        
        return {
            "type": "Object_Match",
            "prompt": analysis_prompt,
            "answer": None,
            "requires_vision": True,
            "hint": "Match the number of objects to the reference!"
        }


class RotationMatchSolver(CaptchaSolver):
    """Solves rotation matching puzzles."""
    
    def solve(self, reference_image: Any, target_image: Any, prompt: str = "") -> Dict[str, Any]:
        """
        Determine rotation needed to match reference orientation.
        
        Args:
            reference_image: Shows the target orientation
            target_image: Image to be rotated
            prompt: The puzzle instruction
            
        Returns:
            Dict with 'answer' (rotation angle or clicks) and 'explanation'
        """
        analysis_prompt = """
        🔄 ROTATION MATCHING TASK
        
        You are given:
        1. REFERENCE image (left) showing the target orientation
        2. ROTATABLE image (right) that needs to be rotated
        
        Your task:
        - Analyze the reference orientation (which direction does it face?)
        - Look at the current rotation of the target image
        - Determine: clockwise (↻) or counter-clockwise (↺) rotation needed
        - Calculate how many clicks/degrees to rotate
        
        💡 TIPS:
        - Identify key features (head, hand, pointing direction)
        - Reference shows the GOAL orientation
        - Use rotation arrows to adjust
        - Match the exact angle/direction
        
        📝 Specify rotation direction and amount (e.g., "2 clicks clockwise").
        """
        
        return {
            "type": "Rotation_Match",
            "prompt": analysis_prompt,
            "answer": None,
            "requires_vision": True,
            "hint": "Rotate to match the reference orientation!"
        }


class ConnectIconSolver(CaptchaSolver):
    """Solves icon/image connection puzzles."""
    
    def solve(self, reference_image: Any, grid_images: List[Any], prompt: str = "") -> Dict[str, Any]:
        """
        Find and connect matching icon from a grid.
        
        Args:
            reference_image: The icon to find
            grid_images: Grid of candidate icons
            prompt: The puzzle instruction
            
        Returns:
            Dict with 'answer' (position/coordinates) and 'explanation'
        """
        analysis_prompt = """
        🔗 ICON CONNECTION TASK
        
        You are given:
        1. REFERENCE image (left) - the icon you need to find
        2. GRID of icons (right) - search area
        
        Your task:
        - Study the reference icon carefully (shape, colors, details)
        - Scan through the grid systematically
        - Find the EXACT MATCH in the grid
        - Note its position (row, column) or use navigation arrows
        - Click to connect/select it
        
        💡 STRATEGY:
        - Look for identical visual appearance
        - Check all available options (use arrows if grid scrolls)
        - Pay attention to small details
        - The match should be pixel-perfect or very close
        
        📝 Identify the position of the matching icon in the grid.
        """
        
        return {
            "type": "Connect_icon",
            "prompt": analysis_prompt,
            "answer": None,
            "requires_vision": True,
            "hint": "Find the exact matching icon in the grid!"
        }


# Factory function to get the appropriate solver
def get_solver_for_type(captcha_type: str, llm=None) -> Optional[CaptchaSolver]:
    """
    Get the appropriate solver for a given CAPTCHA type.
    
    Args:
        captcha_type: Type of CAPTCHA (e.g., "Dice_Count", "Image_Matching")
        llm: Optional language model with vision capabilities
        
    Returns:
        Solver instance or None if type not supported
    """
    solvers = {
        "Dice_Count": DiceCountSolver,
        "Image_Matching": ImageMatchingSolver,
        "Select_Animal": ImageMatchingSolver,  # Same solver
        "Object_Match": ObjectMatchSolver,
        "Rotation_Match": RotationMatchSolver,
        "Connect_icon": ConnectIconSolver,
    }
    
    solver_class = solvers.get(captcha_type)
    if solver_class:
        return solver_class(llm=llm)
    return None


def solve_captcha(captcha_type: str, *args, **kwargs) -> Dict[str, Any]:
    """
    Convenience function to solve a CAPTCHA puzzle.
    
    Args:
        captcha_type: Type of CAPTCHA
        *args, **kwargs: Arguments to pass to the solver
        
    Returns:
        Solution dict with answer and explanation
    """
    solver = get_solver_for_type(captcha_type)
    if solver:
        return solver.solve(*args, **kwargs)
    return {"error": f"No solver available for type: {captcha_type}"}


# Browser-use tool functions (to be registered with the agent)
def dice_count_tool(context: str) -> str:
    """
    Tool for solving dice counting puzzles.
    
    Usage: When you see a dice puzzle, call this tool with the puzzle context.
    """
    solver = DiceCountSolver()
    result = solver.solve(None, context)
    return result["prompt"]


def image_matching_tool(context: str) -> str:
    """
    Tool for solving image/animal matching puzzles.
    
    Usage: When you need to match images, call this tool with the puzzle context.
    """
    solver = ImageMatchingSolver()
    result = solver.solve(None, [], context)
    return result["prompt"]


def object_match_tool(context: str) -> str:
    """
    Tool for solving object counting/matching puzzles.
    
    Usage: When you need to match object quantities, call this tool.
    """
    solver = ObjectMatchSolver()
    result = solver.solve(None, None, context)
    return result["prompt"]


def rotation_match_tool(context: str) -> str:
    """
    Tool for solving rotation matching puzzles.
    
    Usage: When you need to rotate objects to match, call this tool.
    """
    solver = RotationMatchSolver()
    result = solver.solve(None, None, context)
    return result["prompt"]


def connect_icon_tool(context: str) -> str:
    """
    Tool for solving icon connection puzzles.
    
    Usage: When you need to find matching icons in a grid, call this tool.
    """
    solver = ConnectIconSolver()
    result = solver.solve(None, [], context)
    return result["prompt"]


# Export all tools
__all__ = [
    'CaptchaSolver',
    'DiceCountSolver',
    'ImageMatchingSolver',
    'ObjectMatchSolver',
    'RotationMatchSolver',
    'ConnectIconSolver',
    'get_solver_for_type',
    'solve_captcha',
    'dice_count_tool',
    'image_matching_tool',
    'object_match_tool',
    'rotation_match_tool',
    'connect_icon_tool',
]

