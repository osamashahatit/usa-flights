with source as (

    select * from {{ source('bts', 'route_traffic') }}

),

renamed as (

    select
        concat_ws(
            '-', source_month, carrier, region, origin_airport_seq_id,
            dest_airport_seq_id, aircraft_type, aircraft_config, class
        ) as route_traffic_id,
        cast(source_month || '-01' as date) as traffic_month_start_date,

        airline_id,
        unique_carrier as airline_code,
        carrier as airline_reported_code,
        case region
            when 'A' then 'Atlantic'
            when 'D' then 'Domestic'
            when 'I' then 'International'
            when 'L' then 'Latin America'
            when 'P' then 'Pacific'
            when 'S' then 'System'
        end as airline_region_name,

        origin_airport_seq_id as origin_airport_version_id,
        origin_airport_id,
        origin as origin_airport_code,
        dest_airport_seq_id as destination_airport_version_id,
        dest_airport_id as destination_airport_id,
        dest as destination_airport_code,

        aircraft_type as aircraft_type_id,
        aircraft_config as aircraft_configuration_code,
        case aircraft_config
            when '1' then 'Passengers'
            when '2' then 'Freight'
            when '3' then 'Passengers and freight'
            when '4' then 'Seaplane'
        end as aircraft_configuration_name,
        class as service_class_code,
        case class
            when 'F' then 'Scheduled passengers'
            when 'G' then 'Scheduled cargo only'
            when 'L' then 'Unscheduled passengers'
            when 'P' then 'Unscheduled cargo only'
        end as service_class_name,

        cast(departures_scheduled as integer) as scheduled_departure_count,
        cast(departures_performed as integer) as performed_departure_count,
        cast(seats as integer) as available_seat_count,
        cast(passengers as integer) as passenger_count,
        cast(payload as integer) as available_payload_pounds,
        cast(freight as integer) as freight_pounds,
        cast(mail as integer) as mail_pounds,
        cast(ramp_to_ramp as integer) as ramp_to_ramp_time_minutes,
        cast(air_time as integer) as air_time_minutes,
        cast(distance as integer) as route_distance_miles,

        source_month,
        cast(source_downloaded_at as timestamptz) as source_downloaded_at
    from source

)

select * from renamed