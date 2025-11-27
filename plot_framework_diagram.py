#!/usr/bin/env python3
"""
Generate a framework architecture diagram for slides.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
import numpy as np

# Set style
plt.rcParams['figure.figsize'] = (16, 10)
plt.rcParams['font.size'] = 11

fig, ax = plt.subplots(figsize=(16, 10))
fig.patch.set_facecolor('#ffffff')
ax.set_facecolor('#ffffff')
ax.axis('off')

# Colors
color_base = '#667eea'      # Purple
color_tools = '#4ecdc4'     # Teal
color_hints = '#ffd93d'     # Yellow
color_adaptive = '#ff6b6b'  # Red
color_agent = '#95e1d3'     # Light teal
color_browser = '#f38181'   # Light red

# Title
ax.text(0.5, 0.95, 'CAPTCHA Solving Framework Architecture', 
        ha='center', va='top', fontsize=24, fontweight='bold', color='#2c3e50')

# ========== Layer 1: Browser-Use Agent (Base) ==========
base_box = FancyBboxPatch((0.1, 0.75), 0.8, 0.12,
                          boxstyle="round,pad=0.01", 
                          facecolor=color_base, 
                          edgecolor='#333', linewidth=2)
ax.add_patch(base_box)
ax.text(0.5, 0.81, 'Browser-Use Agent', 
        ha='center', va='center', fontsize=16, fontweight='bold', color='white')

# ========== Layer 2: CAPTCHA Tools ==========
# Tools box
tools_box = FancyBboxPatch((0.1, 0.55), 0.8, 0.15,
                           boxstyle="round,pad=0.01",
                           facecolor=color_tools,
                           edgecolor='#333', linewidth=2)
ax.add_patch(tools_box)
ax.text(0.5, 0.68, 'CAPTCHA Solving Tools', 
        ha='center', va='center', fontsize=16, fontweight='bold', color='white')

# Tool components
tool_components = [
    ('DiceSolver', 0.2),
    ('RotationSolver', 0.35),
    ('MatchSolver', 0.5),
    ('ObjectSolver', 0.65),
    ('ConnectSolver', 0.8)
]

for tool_name, x_pos in tool_components:
    tool_circle = Circle((x_pos, 0.625), 0.03, 
                        facecolor='white', edgecolor='#333', linewidth=1.5)
    ax.add_patch(tool_circle)
    ax.text(x_pos, 0.58, tool_name, ha='center', va='top', 
            fontsize=9, color='#2c3e50', fontweight='bold')

# ========== Layer 3: Hints & Detector ==========
# Hints box
hints_box = FancyBboxPatch((0.1, 0.40), 0.35, 0.10,
                           boxstyle="round,pad=0.01",
                           facecolor=color_hints,
                           edgecolor='#333', linewidth=2)
ax.add_patch(hints_box)
ax.text(0.275, 0.45, 'CAPTCHA Hints', 
        ha='center', va='center', fontsize=14, fontweight='bold', color='#2c3e50')

# Detector box
detector_box = FancyBboxPatch((0.55, 0.40), 0.35, 0.10,
                              boxstyle="round,pad=0.01",
                              facecolor=color_hints,
                              edgecolor='#333', linewidth=2)
ax.add_patch(detector_box)
ax.text(0.725, 0.45, 'Type Detector', 
        ha='center', va='center', fontsize=14, fontweight='bold', color='#2c3e50')

# ========== Layer 4: Adaptive Selection (Optional) ==========
adaptive_box = FancyBboxPatch((0.1, 0.20), 0.8, 0.12,
                              boxstyle="round,pad=0.01",
                              facecolor=color_adaptive,
                              edgecolor='#333', linewidth=2, linestyle='--')
ax.add_patch(adaptive_box)
ax.text(0.5, 0.26, 'Adaptive Tool Selection (Optional)', 
        ha='center', va='center', fontsize=14, fontweight='bold', color='white')

# Adaptive components
adaptive_components = [
    ('LLM\nAnalysis', 0.25),
    ('Tool\nSelection', 0.5),
    ('Learning\nHistory', 0.75)
]

for comp_name, x_pos in adaptive_components:
    comp_circle = Circle((x_pos, 0.26), 0.025, 
                        facecolor='white', edgecolor='#333', linewidth=1.5)
    ax.add_patch(comp_circle)
    ax.text(x_pos, 0.26, comp_name, ha='center', va='center', 
            fontsize=8, color='#2c3e50', fontweight='bold')

# ========== Arrows showing flow ==========
# Base to Tools
arrow1 = FancyArrowPatch((0.5, 0.75), (0.5, 0.70),
                        arrowstyle='->', mutation_scale=20, 
                        color='#333', linewidth=2)
ax.add_patch(arrow1)

# Tools to Hints/Detector
arrow2a = FancyArrowPatch((0.35, 0.55), (0.35, 0.50),
                         arrowstyle='->', mutation_scale=15,
                         color='#333', linewidth=1.5)
ax.add_patch(arrow2a)

arrow2b = FancyArrowPatch((0.65, 0.55), (0.65, 0.50),
                          arrowstyle='->', mutation_scale=15,
                          color='#333', linewidth=1.5)
ax.add_patch(arrow2b)

# Hints/Detector to Adaptive
arrow3 = FancyArrowPatch((0.5, 0.40), (0.5, 0.32),
                        arrowstyle='->', mutation_scale=15,
                        color='#333', linewidth=1.5, linestyle='--')
ax.add_patch(arrow3)

# ========== Input/Output ==========
# Input: CAPTCHA Problem
input_box = FancyBboxPatch((0.02, 0.75), 0.06, 0.12,
                          boxstyle="round,pad=0.01",
                          facecolor=color_browser,
                          edgecolor='#333', linewidth=2)
ax.add_patch(input_box)
ax.text(0.05, 0.81, 'CAPTCHA\nProblem', 
        ha='center', va='center', fontsize=10, fontweight='bold', color='white')

# Arrow from input
arrow_input = FancyArrowPatch((0.08, 0.81), (0.10, 0.81),
                             arrowstyle='->', mutation_scale=15,
                             color='#333', linewidth=2)
ax.add_patch(arrow_input)

# Output: Solution
output_box = FancyBboxPatch((0.92, 0.75), 0.06, 0.12,
                            boxstyle="round,pad=0.01",
                            facecolor=color_agent,
                            edgecolor='#333', linewidth=2)
ax.add_patch(output_box)
ax.text(0.95, 0.81, 'Solution\nAnswer', 
        ha='center', va='center', fontsize=10, fontweight='bold', color='#2c3e50')

# Arrow to output
arrow_output = FancyArrowPatch((0.90, 0.81), (0.92, 0.81),
                              arrowstyle='->', mutation_scale=15,
                              color='#333', linewidth=2)
ax.add_patch(arrow_output)

# ========== Legend ==========
legend_elements = [
    mpatches.Patch(facecolor=color_base, edgecolor='#333', label='Browser-Use Agent (Base)'),
    mpatches.Patch(facecolor=color_tools, edgecolor='#333', label='CAPTCHA Solving Tools'),
    mpatches.Patch(facecolor=color_hints, edgecolor='#333', label='Hints & Detector'),
    mpatches.Patch(facecolor=color_adaptive, edgecolor='#333', linestyle='--', label='Adaptive Selection (Optional)'),
]

legend = ax.legend(handles=legend_elements, loc='lower center', 
                   bbox_to_anchor=(0.5, 0.02), ncol=4, 
                   frameon=True, fancybox=True, shadow=True,
                   fontsize=11, framealpha=0.95)
legend.get_frame().set_facecolor('#f8f9fa')

# ========== Feature Labels ==========
ax.text(0.5, 0.15, 'Features: --use-hints | --use-tools | --adaptive-selection', 
        ha='center', va='center', fontsize=12, 
        style='italic', color='#7f8c8d')

plt.tight_layout()

# Save figure
output_file = 'framework_architecture.png'
plt.savefig(output_file, dpi=300, bbox_inches='tight', 
            facecolor='white', edgecolor='none')
print(f'✅ Framework diagram saved to: {output_file}')

# Also save as PDF
output_file_pdf = 'framework_architecture.pdf'
plt.savefig(output_file_pdf, bbox_inches='tight',
            facecolor='white', edgecolor='none')
print(f'✅ PDF saved to: {output_file_pdf}')

# Show plot
plt.show()

