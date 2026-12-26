import gzip
import shutil
import os
import tempfile

from pathlib import Path


def prepare_cloud_files():

    base = Path(__file__).resolve().parent

    assets = base / "cloud_assets"

    # Local application uses existing files
    if not assets.exists():
        return

    files = [
        "data/fyp_logistics.sqlite",
        "data/ml/test.csv",
        "data/ml/dataco_test_predictions.csv",
        "models/dataco_decision_tree.joblib",
        "models/dataco_decision_tree_threshold.json"
    ]

    for name in files:

        destination = base / name

        if destination.exists():
            continue

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        compressed = name.endswith(".sqlite")

        if compressed:
            source = assets / (name + ".gz")
        else:
            source = assets / name

        if not source.exists():
            raise FileNotFoundError(
                f"Missing deployment asset: {name}"
            )

        opener = gzip.open if compressed else open

        with opener(source, "rb") as input_file:

            with tempfile.NamedTemporaryFile(
                dir=destination.parent,
                delete=False
            ) as output_file:

                shutil.copyfileobj(
                    input_file,
                    output_file
                )

                temp_path = output_file.name

        os.replace(temp_path, destination)