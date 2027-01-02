-- Load the sample into an empty database. Every column is text, the same as the real raw tables.
create schema raw;

create table raw.flights as
from read_csv('tests/dbt_sample/flights.csv', all_varchar = true);

create table raw.route_traffic as
from read_csv('tests/dbt_sample/route_traffic.csv', all_varchar = true);

create table raw.airports as
from read_csv('tests/dbt_sample/airports.csv', all_varchar = true);

create table raw.airlines as
from read_csv('tests/dbt_sample/airlines.csv', all_varchar = true);

create table raw.aircraft_types as
from read_csv('tests/dbt_sample/aircraft_types.csv', all_varchar = true);

create table raw.aircraft_inventory as
from read_csv('tests/dbt_sample/aircraft_inventory.csv', all_varchar = true);