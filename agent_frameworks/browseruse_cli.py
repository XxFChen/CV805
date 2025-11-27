"""
Simple CLI to drive the OpenCaptchaWorld benchmark with a browser-use agent.

Usage:
    python -m ocw_agent.cli --url http://127.0.0.1:5000 --llm browser-use --limit 3
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import urlparse, urlunparse

from browser_use import Agent, Browser

# Import CAPTCHA solving tools
try:
    from .tools.captcha_hints import CAPTCHA_HINTS
    from .tools.captcha_solvers import (
        dice_count_tool,
        image_matching_tool,
        object_match_tool,
        rotation_match_tool,
        connect_icon_tool,
    )
    from .tools.captcha_detector import detect_captcha
    from .tools.adaptive_selector import AdaptiveToolSelector, ADAPTIVE_AVAILABLE
    TOOLS_AVAILABLE = True
except ImportError:
    CAPTCHA_HINTS = {}
    TOOLS_AVAILABLE = False
    ADAPTIVE_AVAILABLE = False
    AdaptiveToolSelector = None


def _build_task_prompt(url: str, limit: int, use_hints: bool = False, use_tools: bool = False) -> str:
	"""
	Create the instruction string passed to the browser-use agent.

	Args:
	    url: Fully qualified URL pointing at a running OpenCaptchaWorld instance.
	    limit: Number of puzzles the agent should attempt before finishing.
	    use_hints: Whether to include CAPTCHA solving hints in the prompt.
	    use_tools: Whether to enable CAPTCHA solving tools.
	"""
	# Build CAPTCHA-specific hints only if requested
	hints_section = _build_hints_section() if use_hints else ""
	tools_section = _build_tools_section() if use_tools and TOOLS_AVAILABLE else ""
	puzzle_type_note = "(see PUZZLE TYPE HINTS below)" if use_hints else ""
	tools_note = "(use available tools)" if use_tools and TOOLS_AVAILABLE else ""
	
	instructions = f"""
	You are evaluating Open CaptchaWorld puzzles hosted at {url}.

	Steps you must follow:
	1. Open {url} in a new tab. IMPORTANT: After navigation, wait 5 seconds for the page to fully load.
	2. The puzzle image should be visible near the top. DO NOT scroll more than 2 times - excessive scrolling may cause errors.
	3. For each puzzle:
	   - Read the requirement carefully
	   - Identify the puzzle type {puzzle_type_note} {tools_note}
	   - Take a screenshot if needed to see the puzzle clearly
	   - Analyze the puzzle and determine the solution
	   - Input your answer and click "Submit"
	4. When a new puzzle appears, continue with it.
	5. Stop after you have attempted {limit} puzzle(s) (count both successes and failures).
	6. Return a summary listing puzzle types and results.

	CRITICAL RULES:
	- Wait 5 seconds after navigation for content to load
	- Puzzle image is usually visible at top - limit scrolling to max 2 attempts
	- Take a screenshot before solving to see details clearly
	- Do NOT refresh - it causes session loss

	{hints_section}
	{tools_section}
	"""
	return textwrap.dedent(instructions).strip()


def _build_hints_section() -> str:
	"""Build the puzzle hints section for the task prompt."""
	if not CAPTCHA_HINTS:
		return ""
	
	hints = ["PUZZLE TYPE HINTS:", "=" * 60]
	
	# Add dice hint with emphasis
	if "Dice_Count" in CAPTCHA_HINTS:
		hints.append("""
🎲 DICE PUZZLES (e.g., "Sum up the numbers on all the dice"):
   ⚠️  CRITICAL: Only count the TOP FACE (top surface) of each die!
   ❌ WRONG: Adding all visible faces (top + front + sides)
   ✅ CORRECT: Only add the numbers on the TOP face of each die
   
   METHOD:
   1. Take a screenshot to see all dice clearly
   2. Look at EACH die's TOP surface only
   3. Count dots on top face: Die 1=?, Die 2=?, etc.
   4. Add ONLY the top face numbers
   5. Double-check before submitting
   
   Example: 4 dice with tops showing [2, 5, 1, 6] → Answer = 2+5+1+6 = 14
		""")
	
	# Add geometry hint
	if "Geometry_Click" in CAPTCHA_HINTS:
		hints.append("""
📐 GEOMETRY PUZZLES (e.g., "Click all triangles"):
   - Identify the target shape from instructions
   - Use click action on each matching shape
   - Count carefully to ensure you got all of them
		""")
	
	# Add rotation hint
	if "Rotation_Match" in CAPTCHA_HINTS:
		hints.append("""
🔄 ROTATION PUZZLES (e.g., "Rotate to match"):
   - Compare reference and target images
   - Use rotation controls to match exactly
   - Pay attention to orientation details
		""")
	
	hints.append("=" * 60)
	return "\n".join(hints)


def _build_adaptive_selection_note() -> str:
	"""Build a note about adaptive selection for the task prompt."""
	return """

NOTE: Adaptive tool selection is enabled. The system will intelligently select 
the most appropriate tool for each puzzle and learn from results.

"""


def _build_tools_section() -> str:
	"""Build the CAPTCHA solving tools section for the task prompt."""
	if not TOOLS_AVAILABLE:
		return ""
	
	tools = ["CAPTCHA SOLVING STRATEGIES:", "=" * 60]
	tools.append("""
When you encounter these CAPTCHA types, follow the specific strategies below:

🎲 DICE COUNTING PUZZLES (e.g., "Sum up the numbers on all the dice"):
   STRATEGY:
   1. Take a screenshot to see all dice clearly
   2. Identify each die one by one
   3. For EACH die, look ONLY at the TOP FACE (surface pointing upward)
   4. Count dots or read the number on the top face ONLY
   5. Record: Die 1 top=?, Die 2 top=?, etc.
   6. Add ONLY the top face values together
   7. Double-check before submitting
   
   ⚠️ CRITICAL: Only count the TOP FACE! Do NOT add side/front faces!
   Example: 4 dice with tops [2, 5, 1, 6] → Answer = 14

🔍 IMAGE MATCHING PUZZLES (e.g., "Match the animal"):
   STRATEGY:
   1. Take screenshot to see reference and options
   2. Study the REFERENCE image (usually left side)
   3. Note distinctive features (species, patterns, colors)
   4. Use arrow buttons (← →) to browse ALL available options
   5. Find the EXACT or closest match
   6. Click Submit when found
   
   TIP: Check all options using arrows before deciding!

🔢 OBJECT COUNTING PUZZLES (e.g., "5 x ❤️ - Match This!"):
   STRATEGY:
   1. Look at the REFERENCE (left) showing target quantity
   2. Extract the NUMBER (e.g., "5 x ❤️" means need 5)
   3. Count current objects on right side
   4. Use arrows to adjust:
      - ← (left arrow) = DECREASE count
      - → (right arrow) = INCREASE count
   5. Keep adjusting until count matches reference
   6. Click Submit
   
   TIP: Always verify the target number first!

🔄 ROTATION MATCHING PUZZLES (e.g., "Rotate to match reference"):
   STRATEGY:
   1. Take screenshot of both reference and target
   2. Study REFERENCE orientation (which way does it point?)
   3. Look at current rotation of target image
   4. Determine rotation needed:
      - Clockwise (↻) = right arrow
      - Counter-clockwise (↺) = left arrow
   5. Click rotation arrows until it matches exactly
   6. Click Submit
   
   TIP: Focus on one key feature (hand, head) to determine orientation!

🔗 ICON CONNECTION PUZZLES (e.g., "Match This!" with grid):
   STRATEGY:
   1. Take screenshot to see reference icon and grid
   2. Study REFERENCE icon carefully (shape, colors, details)
   3. Scan the grid systematically (left to right, top to bottom)
   4. Use arrow buttons if grid has multiple pages
   5. Find the EXACT MATCH
   6. Click on the matching icon
   7. Click Submit
   
   TIP: The match should look identical - trust your eyes!

REMEMBER:
- Take screenshots before solving to see details clearly
- Read the puzzle instruction carefully to identify type
- Follow the specific strategy for that puzzle type
- Double-check your answer before submitting
	""")
	
	tools.append("=" * 60)
	return "\n".join(tools)


def _resolve_browser_use_client():
	"""
	Return ChatBrowserUse class, falling back to internal path for older releases.
	"""
	try:
		from browser_use import ChatBrowserUse  # type: ignore

		return ChatBrowserUse
	except ImportError as exc:  # Attribute missing or module not exposing class
		try:
			from browser_use.llm.browser_use.chat import ChatBrowserUse  # type: ignore

			return ChatBrowserUse
		except ImportError as inner_exc:
			raise ImportError(
				'ChatBrowserUse is not available in the installed browser-use package. '
				'Upgrade to the latest release (`pip install -U "browser-use[cli]"`).'
			) from inner_exc
	except Exception as exc:  # pragma: no cover - defensive
		raise ImportError('Failed to load ChatBrowserUse client') from exc


def _create_llm_factory() -> dict[str, Callable[[argparse.Namespace], object]]:
	"""Return a mapping from CLI option to LLM constructor callables."""

	def browser_use_factory(args: argparse.Namespace):
		try:
			ChatBrowserUse = _resolve_browser_use_client()
		except ImportError as exc:
			raise ValueError(str(exc)) from exc
		return ChatBrowserUse(fast=args.fast)

	def openai_factory(args: argparse.Namespace):
		from browser_use import ChatOpenAI

		model = args.model or 'gpt-5-2025-08-07'
		try:
			return ChatOpenAI(model=model)
		except TypeError as exc:
			raise ValueError(f'Invalid OpenAI configuration: {exc}') from exc

	def anthropic_factory(args: argparse.Namespace):
		from browser_use import ChatAnthropic

		model = args.model or 'claude-3-5-sonnet-20241022'
		try:
			return ChatAnthropic(model=model)
		except TypeError as exc:
			raise ValueError(f'Invalid Anthropic configuration: {exc}') from exc

	def google_factory(args: argparse.Namespace):
		from browser_use import ChatGoogle

		model = args.model or 'gemini-2.0-flash'
		try:
			return ChatGoogle(model=model)
		except TypeError as exc:
			raise ValueError(f'Invalid Google configuration: {exc}') from exc

	def groq_factory(args: argparse.Namespace):
		from browser_use import ChatGroq

		model = args.model or 'llama-3.1-70b-versatile'
		try:
			return ChatGroq(model=model)
		except TypeError as exc:
			raise ValueError(f'Invalid Groq configuration: {exc}') from exc

	def azure_factory(args: argparse.Namespace):
		from browser_use import ChatAzureOpenAI

		model = args.model
		if not model:
			raise ValueError('--model is required when using azure-openai (pass via --model)')
		try:
			return ChatAzureOpenAI(model=model)
		except TypeError as exc:
			raise ValueError(f'Invalid Azure OpenAI configuration: {exc}') from exc

	return {
		'browser-use': browser_use_factory,
		'openai': openai_factory,
		'anthropic': anthropic_factory,
		'google': google_factory,
		'groq': groq_factory,
		'azure-openai': azure_factory,
	}


def _configure_logging(verbose: bool) -> Path:
	"""
	Set up logging with both console and file output.
	
	Creates a logs directory and a timestamped log file for each run.
	Captures ALL logs including third-party libraries (browser-use, etc.)
	Returns the path to the log file.
	"""
	level = logging.DEBUG if verbose else logging.INFO
	
	# Create logs directory
	logs_dir = Path('agent_logs')
	logs_dir.mkdir(exist_ok=True)
	
	# Create timestamped log file
	timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
	log_file = logs_dir / f'browseruse_run_{timestamp}.log'
	
	# Remove any existing handlers
	root_logger = logging.getLogger()
	for handler in root_logger.handlers[:]:
		root_logger.removeHandler(handler)
	
	# Create formatters
	detailed_formatter = logging.Formatter(
		'%(asctime)s - %(levelname)-8s [%(name)s] %(message)s',
		datefmt='%Y-%m-%d %H:%M:%S'
	)
	
	console_formatter = logging.Formatter(
		'%(asctime)s [%(levelname)s] %(name)s - %(message)s',
		datefmt='%H:%M:%S'
	)
	
	# File handler - captures ALL logs (including DEBUG from browser-use)
	file_handler = logging.FileHandler(log_file, encoding='utf-8')
	file_handler.setLevel(logging.DEBUG)  # Always capture DEBUG in file
	file_handler.setFormatter(detailed_formatter)
	
	# Console handler - respects verbose flag
	console_handler = logging.StreamHandler()
	console_handler.setLevel(level)
	console_handler.setFormatter(console_formatter)
	
	# Configure root logger to capture EVERYTHING
	root_logger.setLevel(logging.DEBUG)
	root_logger.addHandler(file_handler)
	root_logger.addHandler(console_handler)
	
	# Also configure browser-use specific loggers
	for logger_name in ['Agent', 'BrowserSession', 'tools', 'bubus', 'browser_use']:
		logger = logging.getLogger(logger_name)
		logger.setLevel(logging.DEBUG)
		# Prevent propagation duplication (already handled by root)
		logger.propagate = True
	
	logging.info('=' * 80)
	logging.info('NEW RUN STARTED')
	logging.info('=' * 80)
	logging.info('Log file: %s', log_file.absolute())
	logging.info('Timestamp: %s', timestamp)
	logging.info('All logs (including browser-use) will be saved to: %s', log_file.name)
	logging.info('=' * 80)
	
	return log_file


def _log_puzzle_history(history, base_url: str, debug: bool = False) -> None:
	"""
	Extract and log puzzle information from agent history.
	
	Attempts to identify puzzle images and log them for debugging.
	
	Args:
		history: Agent execution history
		base_url: Base URL of the CAPTCHA server
		debug: If True, dump detailed history structure for debugging
	"""
	import re
	import json
	
	logging.info('=' * 80)
	logging.info('PUZZLE HISTORY ANALYSIS')
	logging.info('=' * 80)
	
	puzzle_count = 0
	detected_images = set()  # Use set to avoid duplicates
	detected_screenshots = set()

	# Normalize base URL to origin (scheme + host[:port])
	try:
		parsed = urlparse(base_url)
		base_origin = urlunparse((parsed.scheme, parsed.netloc, '', '', '', '')) if parsed.scheme and parsed.netloc else base_url
	except Exception:  # pragma: no cover - defensive
		base_origin = base_url
	
	# Debug mode: dump history structure
	if debug:
		logging.info('🔍 DEBUG MODE: Analyzing history structure')
		logging.info('-' * 80)
		for i, item in enumerate(history.history):
			logging.info(f'\n--- History Item #{i + 1} ---')
			logging.info(f'Type: {type(item).__name__}')
			logging.info(f'Attributes: {dir(item)}')
			
			# Log key attributes
			if hasattr(item, 'state'):
				logging.debug(f'Has state: {type(item.state).__name__}')
				if item.state:
					logging.debug(f'State attributes: {dir(item.state)}')
			
			if hasattr(item, 'action'):
				logging.debug(f'Action: {item.action}')
			
			if hasattr(item, 'result'):
				logging.debug(f'Result type: {type(item.result).__name__}')
			
			if hasattr(item, 'model_output'):
				output_preview = str(item.model_output)[:200]
				logging.debug(f'Model output preview: {output_preview}...')
		
		logging.info('-' * 80)
	
	try:
		# Iterate through history to find puzzle-related actions
		for i, item in enumerate(history.history):
			step_info = f"Step {i + 1}"
			
			# Method 1: Check model_output (AI responses often contain image references)
			if hasattr(item, 'model_output'):
				output_str = str(item.model_output)
				img_matches = re.findall(r'captcha_data/([^/]+)/([^"\s<>]+\.(?:png|jpg|jpeg|JPG))', output_str)
				for category, filename in img_matches:
					img_url = f"captcha_data/{category}/{filename}"
					if img_url not in detected_images:
						detected_images.add(img_url)
						puzzle_count += 1
						full_url = f"{base_origin.rstrip('/')}/{img_url.lstrip('/')}"
						logging.info(f'📸 Puzzle #{puzzle_count} - Image: {full_url}')
						logging.info(f'   Category: {category}, File: {filename}')
			
			# Method 2: Check state and element tree
			if hasattr(item, 'state') and item.state:
				state = item.state
				
				# Check URL
				if hasattr(state, 'url') and state.url:
					logging.debug(f'{step_info} - Page URL: {state.url}')
				
				# Check element tree
				if hasattr(state, 'element_tree'):
					elements_str = str(state.element_tree)
					img_matches = re.findall(r'captcha_data/([^/]+)/([^"\s<>]+\.(?:png|jpg|jpeg|JPG))', elements_str)
					for category, filename in img_matches:
						img_url = f"captcha_data/{category}/{filename}"
						if img_url not in detected_images:
							detected_images.add(img_url)
							puzzle_count += 1
							full_url = f"{base_origin.rstrip('/')}/{img_url.lstrip('/')}"
							logging.info(f'📸 Puzzle #{puzzle_count} - Image: {full_url}')
							logging.info(f'   Category: {category}, File: {filename}')
				
				# Check items (selector elements)
				if hasattr(state, 'items') and state.items:
					items_str = str(state.items)
					img_matches = re.findall(r'captcha_data/([^/]+)/([^"\s<>]+\.(?:png|jpg|jpeg|JPG))', items_str)
					for category, filename in img_matches:
						img_url = f"captcha_data/{category}/{filename}"
						if img_url not in detected_images:
							detected_images.add(img_url)
							puzzle_count += 1
							full_url = f"{base_origin.rstrip('/')}/{img_url.lstrip('/')}"
							logging.info(f'📸 Puzzle #{puzzle_count} - Image: {full_url}')
							logging.info(f'   Category: {category}, File: {filename}')
			
			# Method 3: Check result/observation
			if hasattr(item, 'result'):
				result_str = str(item.result)
				img_matches = re.findall(r'captcha_data/([^/]+)/([^"\s<>]+\.(?:png|jpg|jpeg|JPG))', result_str)
				for category, filename in img_matches:
					img_url = f"captcha_data/{category}/{filename}"
					if img_url not in detected_images:
						detected_images.add(img_url)
						puzzle_count += 1
						full_url = f"{base_origin.rstrip('/')}/{img_url.lstrip('/')}"
						logging.info(f'📸 Puzzle #{puzzle_count} - Image: {full_url}')
						logging.info(f'   Category: {category}, File: {filename}')
			
			# Log action information
			if hasattr(item, 'action') and item.action:
				action = item.action
				action_str = str(action)
				
				# Check if action contains answer information
				if 'input' in action_str.lower() or 'text' in action_str.lower():
					# Extract potential answer
					answer_match = re.search(r'text[\'"]?\s*[:=]\s*[\'"]?(\d+|[^,}\'"]+)', action_str)
					if answer_match:
						answer = answer_match.group(1)
						logging.debug(f'{step_info} - Submitted answer: {answer}')

			# Capture screenshot file references
			for candidate in [getattr(item, 'result', None), getattr(item, 'model_output', None)]:
				if not candidate:
					continue
				for screenshot_match in re.findall(r'(browseruse_agent_[^"\s<>]+\.png)', str(candidate)):
					if screenshot_match not in detected_screenshots:
						detected_screenshots.add(screenshot_match)
						logging.info(f'🖼️ Screenshot captured: {screenshot_match}')
	
	except Exception as e:
		logging.warning(f'Could not fully parse history: {e}')
		logging.debug(f'Exception details:', exc_info=True)
	
	if puzzle_count > 0:
		logging.info(f'✅ Total unique puzzle images detected: {puzzle_count}')
	else:
		logging.warning('⚠️  No puzzle image URLs were detected in history')
		if detected_screenshots:
			logging.info('However, the following screenshots were captured during the run:')
			for shot in sorted(detected_screenshots):
				logging.info('  - %s', shot)
		logging.info('Potential reasons:')
		logging.info('  - The puzzle type does not rely on image URLs')
		logging.info('  - Images are embedded directly in the HTML without explicit src attributes')
		logging.info('  - History structure has changed')
	
	logging.info('=' * 80)


def _create_browser(args: argparse.Namespace) -> Browser | None:
	"""
	Create a Browser session if custom configuration is required.

	If no special flags are set, returning None lets browser-use create the default session.
	"""
	browser_kwargs: dict[str, object] = {}
	if args.use_cloud:
		browser_kwargs['use_cloud'] = True
	if args.headless:
		browser_kwargs['headless'] = True
	if args.window_width or args.window_height:
		width = args.window_width or 1280
		height = args.window_height or 720
		browser_kwargs['viewport'] = {'width': width, 'height': height}
		browser_kwargs['window_size'] = {'width': width, 'height': height}	
	# Note: Browser class doesn't accept timeout parameters directly
	# Timeouts are handled by the agent and browser session internally

	return Browser(**browser_kwargs)


async def _run_agent(args: argparse.Namespace) -> int:
	"""Run the browser-use agent with the provided CLI options."""
	llm_factories = _create_llm_factory()
	llm_name = args.llm.lower()

	if llm_name not in llm_factories:
		choices = ', '.join(sorted(llm_factories))
		raise ValueError(f'Unsupported llm "{args.llm}". Choose from: {choices}')

	llm = llm_factories[llm_name](args)
	browser = _create_browser(args)
	use_tools = args.use_tools if hasattr(args, 'use_tools') else False
	use_adaptive = args.adaptive_selection if hasattr(args, 'adaptive_selection') else False
	
	# Initialize adaptive selector if enabled
	adaptive_selector = None
	if use_adaptive and ADAPTIVE_AVAILABLE and AdaptiveToolSelector is not None:
		history_file = args.adaptive_history_file if hasattr(args, 'adaptive_history_file') and args.adaptive_history_file else None
		try:
			adaptive_selector = AdaptiveToolSelector(history_file=history_file, llm=llm)
			logging.info('Adaptive tool selection initialized')
		except Exception as e:
			logging.warning(f'Failed to initialize adaptive selector: {e}')
			use_adaptive = False
	elif use_adaptive:
		logging.warning('Adaptive selection requested but not available')
		use_adaptive = False
	
	task = _build_task_prompt(args.url, args.limit, use_hints=args.use_hints, use_tools=use_tools)
	
	# Enhance task prompt with adaptive selection info
	if use_adaptive:
		task += _build_adaptive_selection_note()
	
	# Log run configuration
	logging.info('=' * 80)
	logging.info('RUN CONFIGURATION')
	logging.info('=' * 80)
	logging.info('URL: %s', args.url)
	logging.info('Puzzle limit: %s', args.limit)
	logging.info('LLM backend: %s', args.llm)
	logging.info('Model: %s', args.model or f'default for {args.llm}')
	logging.info('CAPTCHA hints enabled: %s', args.use_hints)
	logging.info('CAPTCHA tools enabled: %s', use_tools and TOOLS_AVAILABLE)
	logging.info('Adaptive selection enabled: %s', use_adaptive)
	if use_adaptive: 
		logging.info('  - Confidence threshold: %s', args.adaptive_confidence_threshold)
		logging.info('  - History file: %s', args.adaptive_history_file or 'default')
	logging.info('Max steps: %s', args.max_steps)
	logging.info('Max actions per step: %s', args.max_actions_per_step)
	logging.info('=' * 80)

	agent_kwargs = {}
	if args.max_failures is not None:
		agent_kwargs['max_failures'] = args.max_failures
	
	# Note: browser-use doesn't support custom tool registration in the current version
	# Tools are embedded in the prompt instead (see _build_tools_section)
	if use_tools and TOOLS_AVAILABLE:
		logging.info('CAPTCHA solving tools enabled (embedded in prompt)')

	agent = Agent(
		task=task,
		llm=llm,
		browser=browser,
		max_actions_per_step=args.max_actions_per_step,
		include_tool_call_examples=False,
		**agent_kwargs,
	)

	if args.verbose:
		logging.getLogger('browser_use').setLevel(logging.DEBUG)

	try:
		history = await agent.run(max_steps=args.max_steps)
	except ValueError as exc:
		# Commonly raised when the chosen LLM requires API keys.
		logging.error(str(exc))
		return 1

	# Extract and log puzzle information from history
	_log_puzzle_history(history, args.url, args.debug_history if hasattr(args, 'debug_history') else False)

	final_text = history.final_result()
	successful = history.is_successful()
	
	logging.info('=' * 80)
	logging.info('RUN COMPLETED')
	logging.info('=' * 80)
	logging.info('Agent finished. success=%s', successful)
	
	if final_text:
		logging.info('Final summary: %s', final_text)
		print('\nFinal summary:\n')
		print(final_text)
	else:
		logging.warning('Agent did not produce a final summary')
		print('\nAgent did not produce a final summary. Inspect history for details.')

	if history.usage and history.usage.total_cost is not None:
		logging.info('Approximate token cost: %s', history.usage.total_cost)
	
	# Log adaptive selection statistics if enabled
	if use_adaptive and adaptive_selector is not None:
		try:
			stats = adaptive_selector.get_statistics()
			logging.info('=' * 80)
			logging.info('ADAPTIVE SELECTION STATISTICS')
			logging.info('=' * 80)
			logging.info('Total problems solved: %d', stats['total_problems'])
			logging.info('Overall success rate: %.2f%%', stats['overall_success_rate'] * 100)
			logging.info('Tool performance:')
			for tool_name, perf in stats['tool_performance'].items():
				if perf['total_attempts'] > 0:
					logging.info('  - %s: %.2f%% (%d attempts)', 
								tool_name, 
								perf['success_rate'] * 100,
								perf['total_attempts'])
		except Exception as e:
			logging.warning(f'Could not retrieve adaptive statistics: {e}')
	
	logging.info('=' * 80)

	return 0 if successful is not False else 1


def _build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(description='Run a browser-use agent on Open CaptchaWorld puzzles.')
	llm_choices = sorted(_create_llm_factory().keys())
	parser.add_argument('--url', default='http://127.0.0.1:5000', help='URL of the running OpenCaptchaWorld instance.')
	parser.add_argument('--limit', type=int, default=5, help='Number of puzzle attempts before the agent stops.')
	parser.add_argument('--use-hints', action='store_true', help='Enable CAPTCHA solving hints (disabled by default).')
	parser.add_argument('--use-tools', action='store_true', help='Enable CAPTCHA solving tools that provide detailed strategies (disabled by default).')
	parser.add_argument('--adaptive-selection', action='store_true', help='Enable adaptive tool selection with LLM-guided selection and learning (NEW FEATURE, disabled by default).')
	parser.add_argument('--adaptive-confidence-threshold', type=float, default=0.6, help='Confidence threshold for adaptive selection (default: 0.6).')
	parser.add_argument('--adaptive-history-file', type=str, help='Path to adaptive selection history file (default: tools/tool_history.json).')
	parser.add_argument(
		'--llm',
		choices=llm_choices,
		default='browser-use',
		help='LLM backend to use.',
	)
	parser.add_argument('--model', help='Override the model name for the selected LLM (if supported).')
	parser.add_argument('--fast', action='store_true', help='Use the fast ChatBrowserUse model when --llm browser-use.')
	parser.add_argument('--max-steps', type=int, default=1000, help='Maximum agent reasoning steps.')
	parser.add_argument(
		'--max-actions-per-step',
		type=int,
		default=10,
		help='Limit number of browser actions the agent may take per reasoning step.',
	)
	parser.add_argument('--max-failures', type=int, default=100, help='Consecutive failure limit before aborting.')
	parser.add_argument('--navigation-timeout', type=int, default=60, help='Navigation timeout in seconds (default: 60).')
	parser.add_argument('--use-cloud', action='store_true', help='Launch the browser in the Browser Use Cloud.')
	parser.add_argument('--headless', action='store_true', help='Run the local browser in headless mode.')
	parser.add_argument('--window-width', type=int, help='Browser viewport width (pixels).')
	parser.add_argument('--window-height', type=int, help='Browser viewport height (pixels).')
	parser.add_argument('--verbose', action='store_true', help='Enable verbose logging.')
	parser.add_argument('--debug-history', action='store_true', help='Enable detailed history debugging (dumps history structure).')
	return parser


def main(argv: Optional[list[str]] = None) -> int:
	parser = _build_parser()
	args = parser.parse_args(argv)
	log_file = _configure_logging(args.verbose)
	
	print(f'\n📝 Log file: {log_file}')
	print(f'📂 Logs directory: agent_logs/\n')
	
	try:
		result = asyncio.run(_run_agent(args))
		logging.info('Program exit code: %s', result)
		return result
	except KeyboardInterrupt:
		logging.warning('Interrupted by user')
		print('\nInterrupted by user.')
		return 1
	except Exception as exc:  # pylint: disable=broad-except
		logging.exception('Agent run failed: %s', exc)
		return 1


if __name__ == '__main__':
	raise SystemExit(main())
