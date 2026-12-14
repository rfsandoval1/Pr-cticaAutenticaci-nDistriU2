import os
import time

import requests

metadata_url = os.environ["KEYCLOAK_METADATA_URL"]
for attempt in range(90):
    try:
        response = requests.get(metadata_url, timeout=2)
        if response.ok:
            break
    except requests.RequestException:
        pass
    time.sleep(2)
else:
    raise RuntimeError("Keycloak no estuvo disponible después de 3 minutos")

os.execvp("gunicorn", ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"])
