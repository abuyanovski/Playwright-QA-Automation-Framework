"""Colors and banners for the UI tests' printed steps.

The style is saved in tests/ui/AGENTS.md. Tests print their own numbered steps
with print() beside each action; this file keeps the parts every test repeats.
"""

# Terminal colors. RESET returns the text to its normal appearance.
BLUE = "\033[1;34m"
CYAN = "\033[36m"
DIM = "\033[2m"
GREEN = "\033[1;32m"
RESET = "\033[0m"

WIDTH = 50
TITLE_RULE = "=" * WIDTH
PASS_RULE = "-" * WIDTH


def print_title(title: str) -> None:
    """Open a test with a blue banner, for example print_title("TC-39: VALID LOGIN")."""
    heading = f"◆ {title}".center(WIDTH).rstrip()
    print(f"\n{BLUE}{TITLE_RULE}{RESET}")
    print(f"{BLUE}{heading}{RESET}")
    print(f"{BLUE}{TITLE_RULE}{RESET}")


def print_pass(message: str) -> None:
    """Close a test with a green banner. Call it only after every check has passed."""
    print(f"\n{GREEN}{PASS_RULE}{RESET}")
    print(f"{GREEN}✓ PASS: {message}{RESET}")
    print(f"{GREEN}{PASS_RULE}{RESET}")
