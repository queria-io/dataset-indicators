select * from read_json('data/observations.ndjson', format = 'newline_delimited', columns = {'indicator': 'VARCHAR', 'country_code': 'VARCHAR', 'year': 'INTEGER', 'value': 'DOUBLE'})
