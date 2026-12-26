from astroquery.gaia import Gaia

query = """
SELECT TOP 5
    source_id,
    ra,
    dec,
    parallax
FROM gaiadr4.gaia_source
"""

job = Gaia.launch_job_async(query)
results = job.get_results()

print(results)