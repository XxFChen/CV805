#!/usr/bin/env python3
"""
Test script for CAPTCHA solving tools.

This script verifies that all tools are properly installed and functional.
"""

from agent_frameworks.tools import (
    get_captcha_hint,
    detect_captcha,
    solve_captcha,
    dice_count_tool,
    image_matching_tool,
    object_match_tool,
    rotation_match_tool,
    connect_icon_tool,
)


def test_hints():
    """Test CAPTCHA hints system."""
    print("\n" + "="*80)
    print("Test 1: CAPTCHA Hints System")
    print("="*80)
    
    test_prompts = [
        "Sum up the numbers on all the dice",
        "Using the arrows, match the animal in the left and right image",
        "Use the arrows to change the number of objects until it matches",
        "Use the arrows to rotate the object to face in the direction",
        "Find the matching icon in the grid",
    ]
    
    for prompt in test_prompts:
        hint = get_captcha_hint(prompt)
        if hint:
            print(f"\n✅ Prompt: '{prompt[:50]}...'")
            print(f"   Type: {hint['type']}")
            print(f"   Strategy: {hint['strategy']}")
        else:
            print(f"\n❌ No hint found for: '{prompt}'")


def test_detector():
    """Test CAPTCHA detector."""
    print("\n" + "="*80)
    print("Test 2: CAPTCHA Detector")
    print("="*80)
    
    test_cases = [
        ("Sum up the numbers on all the dice", "http://localhost/captcha_data/Dice_Count/dice1.png"),
        ("Match the animal", "http://localhost/captcha_data/Image_Matching/image1.png"),
    ]
    
    for prompt, url in test_cases:
        result = detect_captcha(prompt, url)
        print(f"\n✅ Prompt: '{prompt}'")
        print(f"   Detected type: {result.get('detected_type')}")
        print(f"   URL detected type: {result.get('url_detected_type')}")
        print(f"   Has hint: {bool(result.get('hint'))}")


def test_solvers():
    """Test CAPTCHA solvers."""
    print("\n" + "="*80)
    print("Test 3: CAPTCHA Solvers")
    print("="*80)
    
    solver_tests = [
        ("Dice_Count", "Sum up the numbers on all the dice"),
        ("Image_Matching", "Match the animal"),
        ("Object_Match", "Match the number of objects"),
        ("Rotation_Match", "Rotate to match"),
        ("Connect_icon", "Find the matching icon"),
    ]
    
    for captcha_type, prompt in solver_tests:
        result = solve_captcha(captcha_type, None, prompt)
        if "error" in result:
            print(f"\n❌ {captcha_type}: {result['error']}")
        else:
            print(f"\n✅ {captcha_type}")
            print(f"   Type: {result.get('type')}")
            print(f"   Requires vision: {result.get('requires_vision')}")
            print(f"   Hint: {result.get('hint')}")


def test_tools():
    """Test browser-use tool functions."""
    print("\n" + "="*80)
    print("Test 4: Browser-Use Tool Functions")
    print("="*80)
    
    tools = [
        ("dice_count_tool", dice_count_tool, "dice puzzle context"),
        ("image_matching_tool", image_matching_tool, "matching puzzle context"),
        ("object_match_tool", object_match_tool, "object count context"),
        ("rotation_match_tool", rotation_match_tool, "rotation context"),
        ("connect_icon_tool", connect_icon_tool, "icon connection context"),
    ]
    
    for tool_name, tool_func, context in tools:
        try:
            result = tool_func(context)
            print(f"\n✅ {tool_name}")
            print(f"   Return type: {type(result).__name__}")
            print(f"   Return length: {len(result)} characters")
        except Exception as e:
            print(f"\n❌ {tool_name}: {e}")


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("OpenCaptchaWorld CAPTCHA Tools Test")
    print("="*80)
    
    try:
        test_hints()
        test_detector()
        test_solvers()
        test_tools()
        
        print("\n" + "="*80)
        print("✅ All tests completed!")
        print("="*80)
        
        print("\n📝 Usage Instructions:")
        print("1. Start server: python app.py")
        print("2. Run agent (with tools): python -m agent_frameworks.browseruse_cli --use-tools --limit 5")
        print("3. View logs: tail -f agent_logs/browseruse_run_*.log")
        print("\nDetailed documentation: agent_frameworks/tools/README.md")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())

