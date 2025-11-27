#!/usr/bin/env python3
"""
Generate a beautiful bar chart showing overall CAPTCHA performance comparison.
"""

import matplotlib.pyplot as plt
import numpy as np

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['figure.figsize'] = (10, 8)
plt.rcParams['font.size'] = 12

# Overall performance data
labels = ['Only BrowserUse', '+Tools', '+Framework']
values = [20, 55, 70]  # Percentages

# Create figure with custom colors
fig, ax = plt.subplots(figsize=(10, 8))
fig.patch.set_facecolor('#f8f9fa')
ax.set_facecolor('#ffffff')

# Color scheme
colors = ['#ff6b6b', '#4ecdc4', '#667eea']  # Red, Teal, Purple

# Set up positions
x = np.arange(len(labels))
width = 0.6  # Width of bars

# Create bars
bars = ax.bar(x, values, width,
              color=colors,
              alpha=0.85,
              edgecolor='white',
              linewidth=3)

# Customize axes
ax.set_ylabel('Accuracy (%)', fontsize=14, fontweight='bold', color='#333')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=12, fontweight='bold')
ax.set_ylim(0, 80)

# Add percentage labels on bars
for i, (bar, val) in enumerate(zip(bars, values)):
    ax.text(bar.get_x() + bar.get_width()/2., val + 2,
            f'{val}%',
            ha='center', va='bottom',
            fontsize=16, fontweight='bold',
            color='#2c3e50')

# Add grid
ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5, axis='y')
ax.set_axisbelow(True)

# Style adjustments
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_color('#bdc3c7')
ax.spines['bottom'].set_color('#bdc3c7')

# Add summary text box
summary_text = f'Total Tests: 20 per type\n'
summary_text += f'Average Improvement: +50% (20% → 55% → 70%)'
textstr = summary_text
props = dict(boxstyle='round', facecolor='#ecf0f1', alpha=0.8, edgecolor='#bdc3c7')
ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=10,
        verticalalignment='top', bbox=props)

plt.tight_layout()

# Save figure
output_file = 'captcha_performance_chart.png'
plt.savefig(output_file, dpi=300, bbox_inches='tight', 
            facecolor='#f8f9fa', edgecolor='none')
print(f'✅ Chart saved to: {output_file}')

# Also save as PDF for high quality
output_file_pdf = 'captcha_performance_chart.pdf'
plt.savefig(output_file_pdf, bbox_inches='tight',
            facecolor='#f8f9fa', edgecolor='none')
print(f'✅ PDF saved to: {output_file_pdf}')

# Show plot
plt.show()
