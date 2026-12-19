"""Adapter translating application records into downloadable CSV responses."""
import csv
import io
from flask import Response

class CsvExportAdapter:
    def response(self, filename, sections):
        output = io.StringIO()
        writer = csv.writer(output)
        for title, rows in sections:
            writer.writerow([title])
            if rows:
                keys = list(rows[0].keys())
                writer.writerow(keys)
                for row in rows:
                    values = []
                    for key in keys:
                        value = row.get(key, "")
                        if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
                            value = "'" + value
                        values.append(value)
                    writer.writerow(values)
            else:
                writer.writerow(["No records"])
            writer.writerow([])
        return Response(output.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": f'attachment; filename="{filename}"'})
