with source as (

    select * from {{ source('bts', 'aircraft_types') }}

),

renamed as (

    select
        ac_typeid as aircraft_type_id,
        trim(ssd_name) as aircraft_type_name,
        trim(short_name) as aircraft_type_short_name,
        trim(long_name) as aircraft_type_long_name,
        trim(manufacturer) as aircraft_manufacturer_name,

        ac_group as aircraft_group_code,
        case ac_group
            when '0' then 'Piston or turbine, one engine'
            when '1' then 'Piston, two engines'
            when '2' then 'Piston, three or four engines'
            when '3' then 'Helicopter or short takeoff'
            when '4' then 'Turboprop, one or two engines'
            when '5' then 'Turboprop, four engines'
            when '6' then 'Jet, two engines'
            when '7' then 'Jet, three engines'
            when '8' then 'Jet, four or six engines'
        end as aircraft_group_name,

        {{ parse_bts_date('begin_date') }} as aircraft_type_start_date,
        {{ parse_bts_date('end_date') }} as aircraft_type_end_date,

        cast(source_downloaded_at as timestamptz) as source_downloaded_at
    from source

)

select * from renamed
