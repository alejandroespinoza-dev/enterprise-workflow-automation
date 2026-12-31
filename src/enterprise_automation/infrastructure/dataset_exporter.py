"""Export synthetic financial datasets to supported file formats."""

import csv
import json
from dataclasses import asdict
from pathlib import Path

from openpyxl import Workbook

from enterprise_automation.infrastructure.synthetic_data import (
    FIELD_NAMES,
    SyntheticDataset,
)


class DatasetExporter:
    """Export generated datasets and anomaly manifests."""

    @staticmethod
    def export_csv(
        dataset: SyntheticDataset,
        output_path: Path,
    ) -> Path:
        """Export financial records to a CSV file."""
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with output_path.open(
            "w",
            encoding="utf-8-sig",
            newline="",
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=FIELD_NAMES,
            )

            writer.writeheader()
            writer.writerows(dataset.records)

        return output_path

    @staticmethod
    def export_excel(
        dataset: SyntheticDataset,
        output_path: Path,
    ) -> Path:
        """Export financial records to an Excel workbook."""
        output_path.parent.mkdir(parents=True, exist_ok=True)

        workbook = Workbook(write_only=True)

        worksheet = workbook.create_sheet(title="Financial Records")

        worksheet.append(list(FIELD_NAMES))

        for record in dataset.records:
            worksheet.append([record[field] for field in FIELD_NAMES])

        workbook.save(output_path)

        return output_path

    @staticmethod
    def export_manifest(
        dataset: SyntheticDataset,
        output_path: Path,
    ) -> Path:
        """Export known injected anomalies and generation metadata."""
        output_path.parent.mkdir(parents=True, exist_ok=True)

        manifest = {
            "dataset_type": "synthetic",
            "configuration": asdict(dataset.config),
            "total_records": len(dataset.records),
            "injected_record_count": dataset.injected_record_count,
            "injected_anomaly_count": len(dataset.anomalies),
            "anomalies": [asdict(anomaly) for anomaly in dataset.anomalies],
        }

        with output_path.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                manifest,
                file,
                indent=4,
                ensure_ascii=False,
            )

        return output_path
