# CAPTCHA Solving Tools

This folder contains tools to help AI Agents solve CAPTCHA problems more effectively.

## 📁 File Structure

```
tools/
├── __init__.py              # Package initialization
├── captcha_hints.py         # CAPTCHA type hints library
├── captcha_detector.py      # Real-time CAPTCHA detector
└── README.md               # This document
```

## 🎯 Main Features

### 1. CAPTCHA Hints System (`captcha_hints.py`)

Provides solving hints and strategies for different CAPTCHA types.

#### Supported CAPTCHA Types:

- **Dice_Count** 🎲 - Dice counting
  - **Key Hint**: Only count the numbers on the TOP FACE of each die!
  - **Common Mistake**: Adding all visible faces (top + front + sides)
  - **Correct Approach**: Only look at the topmost number of each die, then add them together

- **Geometry_Click** 📐 - Geometric shape clicking
  - Identify target shape and click precisely

- **Rotation_Match** 🔄 - Rotation matching
  - Rotate image until it matches the reference

- **Image_Recognition** 🖼️ - Image recognition
  - Identify and select the correct image

- **Click_Order** 🔢 - Click order
  - Click elements in the correct sequence

- **Slide_Puzzle** 🧩 - Slide puzzle
  - Drag slider to correct position

### 2. CAPTCHA Detector (`captcha_detector.py`)

Detects CAPTCHA types in real-time and provides context-aware hints.

```python
from tools.captcha_detector import detect_captcha

# Analyze puzzle
result = detect_captcha(
    prompt="Sum up the numbers on all the dice",
    image_url="http://host/captcha_data/Dice_Count/dice16.png"
)

print(result['detected_type'])  # "Dice_Count"
print(result['hint'])           # Detailed solving hint
print(result['recommendations']) # Specific recommendations
```

## 🚀 Usage

### Automatic Integration in CLI

Tools are integrated into `browseruse_cli.py` and will automatically inject relevant hints into the agent's task prompt:

```bash
# CAPTCHA hints will be automatically included when running
python -m agent_frameworks.browseruse_cli \
  --url http://192.168.70.146:7860/ \
  --limit 5
```

### Manual Usage

```python
from agent_frameworks.tools import get_captcha_hint

# Get hint
hint = get_captcha_hint("Sum up the numbers on all the dice")
if hint:
    print(hint['hint'])
    print(f"Strategy: {hint['strategy']}")
```

## 📊 Dice Problem Solution

**Previous Issues** (analyzed from info.log):
- Attempt 1: Calculated all visible faces = 28 ❌
- Attempt 2: Guessed 16 based on filename ❌  
- Attempt 3: Calculated all visible faces = 40 ❌

**Correct Method**:
```python
# For example, seeing 4 dice with top faces showing:
# Die 1 top: 2
# Die 2 top: 5  
# Die 3 top: 1
# Die 4 top: 6

# Correct answer = 2 + 5 + 1 + 6 = 14 ✅
# Wrong answer = Sum of all visible faces ❌
```

## 🔧 Extending Tools

### Adding New CAPTCHA Types

Add new entries in `captcha_hints.py`:

```python
CAPTCHA_HINTS["New_Type"] = {
    "keywords": ["keyword1", "keyword2"],
    "hint": """Hint content""",
    "strategy": "solving_strategy"
}
```

### Adding New Detection Logic

Add new methods to the `CaptchaDetector` class in `captcha_detector.py`.

## 📝 Testing

Test the hints system:

```bash
# Test captcha_hints
python -m agent_frameworks.tools.captcha_hints

# Test captcha_detector  
python -m agent_frameworks.tools.captcha_detector
```

## 💡 Best Practices

1. **Dice Problems**: 
   - ✅ Always look only at the top face
   - ✅ Take a screenshot first, then count
   - ❌ Don't add all visible faces

2. **All Puzzles**:
   - ✅ Read instructions carefully
   - ✅ Identify puzzle type
   - ✅ Use corresponding strategy
   - ✅ Take screenshot to confirm details

## 🤝 Contributing

When adding new CAPTCHA type hints:
1. Add definition in `CAPTCHA_HINTS`
2. Add formatted output in `_build_hints_section()`
3. Test to ensure hints are effective
4. Update this README

## 📞 Issue Reporting

If you find:
- Agent still solving certain puzzle types incorrectly
- Hints are not clear enough
- Need support for new puzzle types

Please add or improve hints in the corresponding files!


