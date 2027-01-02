with source as (

    select * from {{ source('bts', 'aircraft_inventory') }}

),

renamed as (

    select
        concat_ws(
            '-', year, trim(carrier), {{ clean_tail_number('tail_number') }}, trim(serial_number)
        ) as aircraft_inventory_id,
        cast(year as integer) as inventory_year,

        {{ clean_tail_number('tail_number') }} as aircraft_tail_number,
        trim(serial_number) as aircraft_serial_number,
        -- The first three digits are the type. The fourth is not explained by BTS.
        left(aircraft_type, 3) as aircraft_type_id,
        trim(manufacturer) as aircraft_reported_manufacturer_name,
        trim(model) as aircraft_reported_model_name,

        airline_id,
        unique_carrier as airline_code,
        trim(unique_carrier_name) as airline_name,
        trim(carrier) as airline_reported_code,
        trim(carrier_name) as airline_reported_name,

        -- Blank out impossible years, such as 0, 1900 and 2756.
        case
            when cast(manufacture_year as integer) between 1920 and cast(year as integer) + 1
                then cast(manufacture_year as integer)
        end as aircraft_manufacture_year,
        -- One airline wrote the model number, 717 or 737, in place of the seats.
        case
            when cast(number_of_seats as integer) not in (717, 737)
                then cast(number_of_seats as integer)
        end as aircraft_seat_count,
        cast(capacity_in_pounds as integer) as aircraft_capacity_pounds,

        upper(aircraft_status) as aircraft_ownership_code,
        case upper(aircraft_status)
            when 'O' then 'Owned'
            when 'A' then 'Capital lease'
            when 'B' then 'Operating lease'
            when 'L' then 'Not explained by BTS'
        end as aircraft_ownership_name,
        nullif(upper(trim(operating_status)), '') = 'Y' as is_aircraft_operating,

        {{ parse_bts_date('acquisition_date') }} as aircraft_acquisition_date,

        cast(source_downloaded_at as timestamptz) as source_downloaded_at
    from source

)

select * from renamed