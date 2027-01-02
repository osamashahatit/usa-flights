with source as (

    select * from {{ source('bts', 'airlines') }}

),

renamed as (

    select
        carrier_entity || '-' || {{ parse_bts_date('start_date_source') }} as airline_period_id,
        airline_id,
        carrier_entity as airline_entity_id,

        unique_carrier as airline_code,
        trim(unique_carrier_name) as airline_name,
        carrier as airline_reported_code,
        trim(carrier_name) as airline_reported_name,
        region as airline_region_name,

        carrier_group_new as airline_group_code,
        case carrier_group_new
            when '0' then 'Foreign'
            when '1' then 'Large regional'
            when '2' then 'National'
            when '3' then 'Major'
            when '4' then 'Medium regional'
            when '5' then 'Small certificated'
            when '6' then 'Commuter'
            when '7' then 'All cargo'
            when '9' then 'Commuter, Essential Air Service'
        end as airline_group_name,

        {{ parse_bts_date('start_date_source') }} as airline_period_start_date,
        {{ parse_bts_date('thru_date_source') }} as airline_period_end_date,

        cast(source_downloaded_at as timestamptz) as source_downloaded_at
    from source

)

select * from renamed