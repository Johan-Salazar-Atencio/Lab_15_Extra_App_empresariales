"""TUS reseñas (tarea 4). El comentario lo escribe cualquiera: es dato no confiable."""
from django.template import Context, Template

# Django templates escape {{ ... }} by default: no |safe, no mark_safe and no HTML glued by hand.
_TEMPLATE = Template(
    "<ul>{% for r in reviews %}<li><b>{{ r.user.username }}</b>: {{ r.comment }}</li>{% endfor %}</ul>"
)


def render_reviews(reviews):
    """Return the HTML list of reviews; the stored text is escaped here, when it is shown."""
    return _TEMPLATE.render(Context({"reviews": reviews}))
