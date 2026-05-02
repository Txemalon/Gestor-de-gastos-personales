from django import template

register = template.Library()

@register.filter
def lookup(dictionary, key):
    """
    Filtro personalizado para acceder a valores de diccionario en templates
    Uso: {{ dict|lookup:key }}
    """
    return dictionary.get(key)

@register.filter
def get_item(dictionary, key):
    """
    Alternativa para acceder a valores de diccionario
    Uso: {{ dict|get_item:key }}
    """
    return dictionary.get(key)