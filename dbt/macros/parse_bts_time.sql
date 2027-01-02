
{# Read a time written as HHMM, such as 0905. BTS sometimes writes midnight as 2400 instead of 0000. #}
{% macro parse_bts_time(column_name) -%}
    cast(strptime(replace({{ column_name }}, '2400', '0000'), '%H%M') as time)
{%- endmacro %}