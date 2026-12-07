{% macro aging_bucket(days_past_due) %}
    case
        when {{ days_past_due }} is null or {{ days_past_due }} <= 0 then '0. Current'
        when {{ days_past_due }} <= 30 then '1. 1-30 days'
        when {{ days_past_due }} <= 60 then '2. 31-60 days'
        when {{ days_past_due }} <= 90 then '3. 61-90 days'
        else '4. >90 days'
    end
{% endmacro %}
