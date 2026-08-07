from django.core.management.base import BaseCommand
import pandas as pd
from core.models import Job

class Command(BaseCommand):
    help = "Import jobs from Naukri CSV dataset"

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help="Path to naukri.csv")

    def handle(self, *args, **kwargs):
        csv_file = kwargs['csv_file']
        df = pd.read_csv(csv_file)

        count = 0
        for _, row in df.iterrows():
            title = row.get("jobtitle", "")
            description = row.get("jobdescription", "")
            skills = row.get("skills", "")

            if pd.notna(title) and pd.notna(skills):
                Job.objects.create(
                    title=title,
                    description=description if pd.notna(description) else "",
                    required_skills=skills,
                    source="Naukri"
                )
                count += 1

        self.stdout.write(self.style.SUCCESS(f"Imported {count} jobs into database"))
