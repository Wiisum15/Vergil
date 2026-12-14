# Tool registry. To add a tool: write it in a module here, import it, add one line to TOOLS.
from .wikipedia import get_wikipedia_articles, get_wikipedia_summary
from .web_search import web_search
from .calculator import calculate
from .clock import get_time, get_date
from .weather import get_weather
from .govee_lights import detect_govee_devices, turn_govee_command, set_govee_color, set_govee_brightness

TOOLS = {
    'get_time': get_time,
    'get_date': get_date,
    'get_weather': get_weather,
    'detect_govee_devices': detect_govee_devices,
    'turn_govee_command': turn_govee_command,
    'set_govee_color': set_govee_color,
    'set_govee_brightness': set_govee_brightness,
    'calculate': calculate,
    'get_wikipedia_articles': get_wikipedia_articles,
    'get_wikipedia_summary': get_wikipedia_summary,
    'web_search': web_search
}
