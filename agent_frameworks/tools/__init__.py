"""
Tools for helping agents solve CAPTCHA puzzles.
"""

from .captcha_hints import get_captcha_hint, CAPTCHA_HINTS
from .captcha_detector import detect_captcha, CaptchaDetector
from .captcha_solvers import (
    get_solver_for_type,
    solve_captcha,
    dice_count_tool,
    image_matching_tool,
    object_match_tool,
    rotation_match_tool,
    connect_icon_tool,
)

__all__ = [
    'get_captcha_hint',
    'CAPTCHA_HINTS',
    'detect_captcha',
    'CaptchaDetector',
    'get_solver_for_type',
    'solve_captcha',
    'dice_count_tool',
    'image_matching_tool',
    'object_match_tool',
    'rotation_match_tool',
    'connect_icon_tool',
]


