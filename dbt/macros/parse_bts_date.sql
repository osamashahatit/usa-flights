
{# Read a BTS date such as "1/1/1990 12:00:00 AM". Years 1753 and 9999 mean there is no date. #}
{% macro parse_bts_date(column_name) -%}
    case
        when year(strptime({{ column_name }}, '%m/%d/%Y %I:%M:%S %p')) not in (1753, 9999)
            then cast(strptime({{ column_name }}, '%m/%d/%Y %I:%M:%S %p') as date)
    end
{%- endmacro %}