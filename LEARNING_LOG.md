### 1. Initial Connection Testing

INFO: Query finished. [astroquery.utils.tap.core]
     source_id              ra                dec                parallax      
                           deg                deg                  mas         
------------------- ------------------ ------------------ ---------------------
2206764165304121984  341.9953229781384  60.48771938448403    0.3896722585873982
2206764199666111232  342.0262985125719  60.50179168396528    0.5425656060046926
2206764371468078848 342.13010505923603 60.492915613209824    0.5024324549781884
2206765230462430080 341.98602352808433  60.52339689071275                    --
2206766433049164416 342.27809974051877 60.582726618109746 -0.012311019844629333



1. Embedded Unit (deg, mas) : The second header line right under the column names, That's an Astropy Table keeping the physical units attached to each column.

2. Row 4 (--) : It's a NULL where gaia has no parallax solution. These needs to handled carefully later on, for JSON for SLM or else it will choke or emit invalid NaN's

3. Row 5 : (-0.012311...) A negative parallax showed up this early... For very distant stars, measurment noise can push a tiny true parallax below zero. If an agent natively computes 1000 / parallax, it will report negative distance (we can filter in our pipeline parallax > 0 and parallax_over_error > 10)

4. All 5 stars clustered in one tiny patch of sky (ra ~342°, dec ~60.5°) : because `source_id` encodes sky position, running `SELECT TOP 5` without `ORDER BY random_index` pulls neighboring stars from one corner of the sky rather than a representative sample.

5. HTTP 503 : requests.exceptions.HTTPError: Error 503:
Server overloaded: synchronous job rejected due to maximum number of synchronous queued jobs (150) reached. Please, try again later.

used `async` instead of `sync`

=====================================================================================

### 2. Pulling Live Gaia DR4 Schema

1.   raise requests.exceptions.HTTPError(errMsg)
     requests.exceptions.HTTPError: Error 500:

     HTTP 500 means a server-side timeout when the archive is busy, or an unhandled ADQL syntax error on an async job.

     That's why i'm building the local SQL validator(sqlglot).

