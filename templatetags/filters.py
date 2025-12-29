from django import template

register = template.Library()

@register.filter
def times(number):
    """
    Allows iteration for a number of times in a template.
    Usage: {% for i in value|times %}...{% endfor %}
    """
    try:
        # Ensure it's a positive integer for range()
        return range(int(number))
    except (TypeError, ValueError):
        return range(0)