"""
Custom template tags and filters for the Kalolsavam management system.
"""

from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """
    Get an item from a dictionary or attribute from an object using a key.
    Usage: {{ dict|get_item:key }} or {{ object|get_item:'attribute' }}
    """
    if dictionary and key:
        # Try dictionary access first
        if isinstance(dictionary, dict):
            return dictionary.get(key)
        # Try attribute access for objects
        else:
            return getattr(dictionary, key, None)
    return None


@register.filter
def default_if_none(value, default):
    """
    Return default value if the value is None.
    Usage: {{ value|default_if_none:"default_value" }}
    """
    return default if value is None else value