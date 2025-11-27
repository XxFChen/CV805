"""
Real-time CAPTCHA puzzle detector that provides hints during agent execution.

This tool monitors the page content and provides context-aware hints.
"""

import re
from typing import Optional, Dict
from .captcha_hints import CAPTCHA_HINTS


class CaptchaDetector:
    """Detects CAPTCHA type from page content and provides hints."""
    
    def __init__(self):
        self.detected_types = []
        self.hint_cache = {}
    
    def detect_from_prompt(self, prompt_text: str) -> Optional[Dict]:
        """
        Detect CAPTCHA type from the puzzle prompt.
        
        Args:
            prompt_text: The puzzle instruction text
            
        Returns:
            Dict with detection info and hints, or None
        """
        if not prompt_text:
            return None
        
        prompt_lower = prompt_text.lower()
        
        # Check each CAPTCHA type
        for captcha_type, info in CAPTCHA_HINTS.items():
            keywords = info.get("keywords", [])
            matches = [kw for kw in keywords if kw.lower() in prompt_lower]
            
            if matches:
                return {
                    "type": captcha_type,
                    "confidence": len(matches) / len(keywords),
                    "matched_keywords": matches,
                    "hint": info["hint"],
                    "strategy": info["strategy"]
                }
        
        return None
    
    def detect_from_url(self, url: str) -> Optional[str]:
        """
        Extract CAPTCHA type from image URL.
        
        Args:
            url: Image URL like "http://host/captcha_data/Dice_Count/dice16.png"
            
        Returns:
            CAPTCHA type string or None
        """
        # Pattern: /captcha_data/{TYPE}/filename
        match = re.search(r'/captcha_data/([^/]+)/', url)
        if match:
            return match.group(1)
        return None
    
    def get_hint_for_type(self, captcha_type: str) -> Optional[str]:
        """Get hint for a specific CAPTCHA type."""
        if captcha_type in CAPTCHA_HINTS:
            return CAPTCHA_HINTS[captcha_type]["hint"]
        return None
    
    def analyze_page(self, prompt: str, image_url: Optional[str] = None) -> Dict:
        """
        Comprehensive analysis of current puzzle.
        
        Args:
            prompt: The puzzle instruction text
            image_url: Optional image URL for additional context
            
        Returns:
            Analysis dict with type, hints, and recommendations
        """
        result = {
            "prompt": prompt,
            "detected_type": None,
            "hint": None,
            "recommendations": []
        }
        
        # Try detection from prompt
        prompt_detection = self.detect_from_prompt(prompt)
        if prompt_detection:
            result["detected_type"] = prompt_detection["type"]
            result["hint"] = prompt_detection["hint"]
            result["strategy"] = prompt_detection["strategy"]
            result["confidence"] = prompt_detection["confidence"]
        
        # Try detection from URL if available
        if image_url:
            url_type = self.detect_from_url(image_url)
            if url_type:
                result["url_detected_type"] = url_type
                # If we have hint for this type, add it
                if not result["hint"] and url_type in CAPTCHA_HINTS:
                    result["hint"] = CAPTCHA_HINTS[url_type]["hint"]
                    result["detected_type"] = url_type
        
        # Add type-specific recommendations
        if result["detected_type"] == "Dice_Count":
            result["recommendations"] = [
                "Take a screenshot to see the dice clearly",
                "Count ONLY the top face of each die",
                "Double-check your count before submitting",
                "Common mistake: adding all visible faces (wrong!)"
            ]
        
        return result


# Singleton instance
_detector = CaptchaDetector()


def detect_captcha(prompt: str, image_url: Optional[str] = None) -> Dict:
    """
    Convenience function to detect CAPTCHA and get hints.
    
    Args:
        prompt: Puzzle instruction text
        image_url: Optional image URL
        
    Returns:
        Detection and hint information
    """
    return _detector.analyze_page(prompt, image_url)


# Test
if __name__ == "__main__":
    detector = CaptchaDetector()
    
    # Test dice detection
    print("Test 1: Dice puzzle")
    print("-" * 60)
    result = detector.analyze_page(
        "Sum up the numbers on all the dice",
        "http://192.168.70.146:7860/captcha_data/Dice_Count/dice16.png"
    )
    print(f"Type: {result['detected_type']}")
    print(f"Confidence: {result.get('confidence', 'N/A')}")
    print(f"Hint:\n{result['hint']}")
    print(f"Recommendations: {result.get('recommendations', [])}")
    print("\n")
    

