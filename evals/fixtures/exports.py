def download_report(client, report_id):
    job = client.start_export(report_id)
    status = client.status(job)
    if status["state"] == "failed":
        raise RuntimeError(status["reason"])
    return client.download(job)
