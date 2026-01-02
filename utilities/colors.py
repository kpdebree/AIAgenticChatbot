from colorama import Fore

def get_fore_color(color_name):
    """Map color names to colorama.Fore attributes."""
    color_map = {
        "BLACK": Fore.BLACK,
        "RED": Fore.RED,
        "GREEN": Fore.GREEN,
        "YELLOW": Fore.YELLOW,
        "BLUE": Fore.BLUE,
        "MAGENTA": Fore.MAGENTA,
        "CYAN": Fore.CYAN,
        "WHITE": Fore.WHITE
    }
    return color_map.get(color_name.upper(), Fore.WHITE)  # Default to WHITE if invalid
