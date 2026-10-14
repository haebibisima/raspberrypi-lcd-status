import os
from typing import Any, Dict, List

import yaml


def _require_mapping(value: Any, where: str) -> Dict[str, Any]:
  """Return value as a mapping, or raise with a message that names the problem."""
  if value is None:
    raise ValueError(f"The {where} section is empty.")
  if not isinstance(value, dict):
    raise ValueError(f"The {where} section must be a mapping, got {type(value).__name__}.")
  return value


def _validate_items(items: Any) -> List[Dict[str, Any]]:
  if items is None:
    raise ValueError("The configuration must contain an 'items' list.")
  if not isinstance(items, list):
    raise ValueError(f"'items' must be a list, got {type(items).__name__}.")
  if not items:
    raise ValueError("'items' is empty - there is nothing for the display to show.")
  for index, item in enumerate(items):
    if not isinstance(item, dict) or len(item) != 1:
      raise ValueError(
        f"items[{index}] must be a single-entry mapping of monitor name to options, got {item!r}.")
  return items


def _validate_delay(delay: Any) -> float:
  if delay is None:
    raise ValueError("The configuration must contain a 'delay' in seconds.")
  if isinstance(delay, bool) or not isinstance(delay, (int, float)):
    raise ValueError(f"'delay' must be a number of seconds, got {type(delay).__name__}.")
  if delay <= 0:
    raise ValueError(f"'delay' must be greater than zero, got {delay}.")
  return float(delay)


# Load configuration from YAML file
def load_config(filename: str) -> Dict[str, Any]:
  """Load and return the monitoring configuration from a YAML file.

  The shape is validated here rather than where it is used: a mistyped config
  should fail before the LCD is initialised and cleared, not halfway through the
  first update with the panel blank.
  """
  if not os.path.isfile(filename):
    raise FileNotFoundError(f"Configuration file '{filename}' not found.")

  if os.path.getsize(filename) == 0:
    raise ValueError(f"Configuration file '{filename}' is empty.")

  try:
    with open(filename, 'r') as file:
      document = yaml.safe_load(file)
  except yaml.YAMLError as e:
    raise ValueError(f"Error parsing YAML file '{filename}': {e}")

  if document is None:
    raise ValueError(f"Configuration file '{filename}' has no content.")
  if not isinstance(document, dict):
    raise ValueError(
      f"Configuration file '{filename}' must be a mapping at the top level, "
      f"got {type(document).__name__}.")
  if 'monitoring' not in document:
    raise KeyError("The configuration file must contain a 'monitoring' section.")

  monitoring = _require_mapping(document['monitoring'], 'monitoring')
  monitoring['items'] = _validate_items(monitoring.get('items'))
  monitoring['delay'] = _validate_delay(monitoring.get('delay'))
  return monitoring
