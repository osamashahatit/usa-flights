with source as (

    select * from {{ source('bts', 'airports') }}

),

renamed as (

    select
        airport_seq_id as airport_version_id,
        airport_id,
        airport as airport_code,
        trim(display_airport_name) as airport_name,
        trim(display_airport_city_name_full) as airport_city_name,

        airport_state_fips as airport_state_fips_code,
        airport_state_code,
        airport_state_name,
        airport_country_code_iso as airport_country_code,
        airport_country_name,

        city_market_id,
        trim(display_city_market_name_full) as city_market_name,

        cast(latitude as double) as airport_latitude,
        cast(longitude as double) as airport_longitude,

        -- "-0330" means 3 hours 30 minutes behind UTC, which is -210 minutes.
        cast(left(utc_local_time_variation, 3) as integer) * 60
            + cast(left(utc_local_time_variation, 1) || right(utc_local_time_variation, 2) as integer)
            as airport_utc_offset_minutes,

        airport_is_latest = '1' as is_latest_airport_version,
        airport_is_closed = '1' as is_airport_closed,

        {{ parse_bts_date('airport_start_date') }} as airport_version_start_date,
        {{ parse_bts_date('airport_thru_date') }} as airport_version_end_date,

        cast(source_downloaded_at as timestamptz) as source_downloaded_at
    from source

)

select * from renamed