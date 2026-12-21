
import re
import markdown
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def markdown_format(value):

    if not value:
        return ""

    # Remove escaped Markdown characters
    value = re.sub(r'\\([*#_|`])', r'\1', value)

    # Convert HTML break tags into new lines
    value = re.sub(
        r'<br\s*/?>',
        '\n',
        value,
        flags=re.IGNORECASE
    )

    # Convert Markdown into HTML
    html = markdown.markdown(
        value,
        extensions=[
            'extra',
            'tables',
            'fenced_code'
        ]
    )

    return mark_safe(html)
