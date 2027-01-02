-- Take a small sample of each raw table and save it as CSV files, for the dbt check in CI.

-- Five flights of each kind: on time, cancelled, diverted, landed at 2400 and so on.
create temp table flights as
select * from raw.flights
where source_month = '2026-10'
qualify row_number() over (
    partition by cancellation_code, div_airport_landings, wheels_on = '2400'
    order by flight_date, operating_airline, flight_number_operating_airline, origin_airport_id
) <= 5;

create temp table route_traffic as
select * from raw.route_traffic
where source_month = '2026-09'
qualify row_number() over (
    partition by region, class, aircraft_config
    order by unique_carrier, origin_airport_id, dest_airport_id, aircraft_type
) <= 5;

-- Only the airports and airlines that the sample uses, so every link still works.
create temp table airports as
select * from raw.airports
where airport_id in (
    select unnest([origin_airport_id, dest_airport_id, div1_airport_id, div2_airport_id, div3_airport_id])
    from flights
    union all
    select unnest([origin_airport_id, dest_airport_id]) from route_traffic
);

create temp table airlines as
select * from raw.airlines
where unique_carrier in (
    select unnest([marketing_airline_network, operating_airline]) from flights
    union all
    select unique_carrier from route_traffic
);

create temp table aircraft_types as
select * from raw.aircraft_types;

create temp table aircraft_inventory as
select * from raw.aircraft_inventory
where trim(tail_number) in (select tail_number from flights);

copy flights to 'tests/dbt_sample/flights.csv';
copy route_traffic to 'tests/dbt_sample/route_traffic.csv';
copy airports to 'tests/dbt_sample/airports.csv';
copy airlines to 'tests/dbt_sample/airlines.csv';
copy aircraft_types to 'tests/dbt_sample/aircraft_types.csv';
copy aircraft_inventory to 'tests/dbt_sample/aircraft_inventory.csv';