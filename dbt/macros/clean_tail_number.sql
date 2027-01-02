
{# Write a tail number one way: capitals, only letters and digits, and an N in front if it starts with a digit. #}
{% macro clean_tail_number(column_name) -%}
    regexp_replace(
        regexp_replace(upper({{ column_name }}), '[^A-Z0-9]', '', 'g'),
        '^([0-9])', 'N\1'
    )
{%- endmacro %}