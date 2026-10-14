import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from configuration import load_config  # noqa: E402


def write(text: str) -> str:
  fd, path = tempfile.mkstemp(suffix=".yaml")
  with os.fdopen(fd, "w") as fh:
    fh.write(text)
  return path


class LoadConfigTests(unittest.TestCase):
  def test_valid_config_is_returned(self):
    path = write("monitoring:\n  delay: 5\n  items:\n    - ContainerMonitor:\n        name: web\n")
    try:
      cfg = load_config(path)
      self.assertEqual(cfg["delay"], 5.0)
      self.assertEqual(cfg["items"], [{"ContainerMonitor": {"name": "web"}}])
    finally:
      os.unlink(path)

  def test_missing_file(self):
    with self.assertRaises(FileNotFoundError):
      load_config("/nonexistent/config.yaml")

  def test_empty_file(self):
    path = write("")
    try:
      with self.assertRaises(ValueError):
        load_config(path)
    finally:
      os.unlink(path)

  def test_top_level_not_a_mapping(self):
    path = write("- just\n- a list\n")
    try:
      with self.assertRaises(ValueError):
        load_config(path)
    finally:
      os.unlink(path)

  def test_missing_monitoring_section(self):
    path = write("other: true\n")
    try:
      with self.assertRaises(KeyError):
        load_config(path)
    finally:
      os.unlink(path)

  def test_monitoring_not_a_mapping(self):
    path = write("monitoring: hello\n")
    try:
      with self.assertRaises(ValueError):
        load_config(path)
    finally:
      os.unlink(path)

  def test_items_empty(self):
    path = write("monitoring:\n  delay: 5\n  items: []\n")
    try:
      with self.assertRaises(ValueError):
        load_config(path)
    finally:
      os.unlink(path)

  def test_items_entry_with_two_keys(self):
    path = write("monitoring:\n  delay: 5\n  items:\n    - A: {}\n      B: {}\n")
    try:
      with self.assertRaises(ValueError):
        load_config(path)
    finally:
      os.unlink(path)

  def test_delay_must_be_positive_number(self):
    for bad in ("delay: 0", "delay: -1", "delay: soon"):
      path = write("monitoring:\n  %s\n  items:\n    - A: {}\n" % bad)
      try:
        with self.assertRaises(ValueError):
          load_config(path)
      finally:
        os.unlink(path)


if __name__ == "__main__":
  unittest.main()
