from pathlib import Path
t = (Path.home() / '.config/gcloud/application_default_credentials.json').read_text()
