with source as (

    select * from {{ source('bts', 'flights') }}

),

renamed as (

    select
        concat_ws(
            '-', flight_date, operating_airline, flight_number_operating_airline, origin_airport_id
        ) as flight_id,
        cast(flight_date as date) as flight_date,

        dot_id_marketing_airline as marketing_airline_id,
        marketing_airline_network as marketing_airline_code,
        flight_number_marketing_airline as marketing_airline_flight_number,
        dot_id_operating_airline as operating_airline_id,
        operating_airline as operating_airline_code,
        flight_number_operating_airline as operating_airline_flight_number,
        ends_with(
            operated_or_branded_code_share_partners, '_CODESHARE'
        ) as is_operated_by_partner,
        originally_scheduled_code_share_airline as originally_scheduled_airline_code,
        flight_num_originally_scheduled_code_share_airline
            as originally_scheduled_airline_flight_number,
        {{ clean_tail_number('tail_number') }} as aircraft_tail_number,

        origin_airport_seq_id as origin_airport_version_id,
        origin_airport_id,
        origin as origin_airport_code,
        dest_airport_seq_id as destination_airport_version_id,
        dest_airport_id as destination_airport_id,
        dest as destination_airport_code,
        cast(distance as integer) as route_distance_miles,

        {{ parse_bts_time('crs_dep_time') }} as scheduled_departure_time_local,
        {{ parse_bts_time('dep_time') }} as actual_departure_time_local,
        cast(dep_delay as integer) as departure_delay_minutes,
        cast(taxi_out as integer) as taxi_out_minutes,
        {{ parse_bts_time('wheels_off') }} as takeoff_time_local,
        {{ parse_bts_time('wheels_on') }} as landing_time_local,
        cast(taxi_in as integer) as taxi_in_minutes,
        {{ parse_bts_time('crs_arr_time') }} as scheduled_arrival_time_local,
        {{ parse_bts_time('arr_time') }} as actual_arrival_time_local,
        cast(arr_delay as integer) as arrival_delay_minutes,

        cast(crs_elapsed_time as integer) as scheduled_flight_time_minutes,
        cast(actual_elapsed_time as integer) as actual_flight_time_minutes,
        cast(air_time as integer) as air_time_minutes,

        cast(cancelled as integer) = 1 as is_cancelled,
        cancellation_code as cancellation_reason_code,
        case cancellation_code
            when 'A' then 'Airline'
            when 'B' then 'Extreme weather'
            when 'C' then 'Air system'
            when 'D' then 'Security'
        end as cancellation_reason_name,
        cast(diverted as integer) = 1 as is_diverted,

        cast(carrier_delay as integer) as airline_delay_minutes,
        cast(weather_delay as integer) as weather_delay_minutes,
        cast(nas_delay as integer) as air_system_delay_minutes,
        cast(security_delay as integer) as security_delay_minutes,
        cast(late_aircraft_delay as integer) as late_aircraft_delay_minutes,

        -- Filled only if the plane left the gate and came back, or was then cancelled.
        {{ parse_bts_time('first_dep_time') }} as gate_return_first_departure_time_local,
        cast(total_add_g_time as integer) as gate_return_total_ground_minutes,
        cast(longest_add_g_time as integer) as gate_return_longest_ground_minutes,

        -- BTS writes 9 when the plane went back to its origin airport. It is a code, not nine landings.
        nullif(cast(div_airport_landings as integer), 9) as diversion_landing_count,
        div_airport_landings = '9' as is_returned_to_origin,
        cast(div_reached_dest as integer) = 1 as is_destination_reached_after_diversion,
        cast(div_actual_elapsed_time as integer) as diverted_flight_time_minutes,
        cast(div_arr_delay as integer) as diverted_arrival_delay_minutes,
        cast(div_distance as integer) as diverted_distance_left_miles,

        -- BTS repeats the same eight columns for up to five landings, so write them in a loop.
        {% for n in range(1, 6) %}
        div{{ n }}_airport_seq_id as diversion_{{ n }}_airport_version_id,
        div{{ n }}_airport_id as diversion_{{ n }}_airport_id,
        div{{ n }}_airport as diversion_{{ n }}_airport_code,
        {{ parse_bts_time('div' ~ n ~ '_wheels_on') }} as diversion_{{ n }}_landing_time_local,
        {{ parse_bts_time('div' ~ n ~ '_wheels_off') }} as diversion_{{ n }}_takeoff_time_local,
        cast(div{{ n }}_total_g_time as integer) as diversion_{{ n }}_total_ground_minutes,
        cast(div{{ n }}_longest_g_time as integer) as diversion_{{ n }}_longest_ground_minutes,
        {{ clean_tail_number('div' ~ n ~ '_tail_num') }} as diversion_{{ n }}_aircraft_tail_number,
        {% endfor %}

        source_month,
        cast(source_modified_at as timestamptz) as source_modified_at
    from source

)

select * from renamed