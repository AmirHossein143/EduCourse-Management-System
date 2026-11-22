from django import template


register = template.Library()


@register.filter
def price_display(value):
    """نمایش هزینه دوره؛ مثلاً 1500000 به «1,500,000 تومان» و صفر به «رایگان» تبدیل می‌شود."""
    if not value:
        return "رایگان"
    return f"{int(value):,} تومان"
