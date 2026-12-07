{% macro monthly_depreciation(purchase_price) %}
    {{ purchase_price }} * (1 - {{ var('residual_value_rate') }}) / {{ var('useful_life_months') }}
{% endmacro %}
