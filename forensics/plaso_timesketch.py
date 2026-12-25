#!/usr/bin/env python3
"""
Plaso Super-Timeline & Timesketch API Ingest Automation
Generates time-sequenced event timelines from memory artifacts and syncs to Timesketch.
"""

import os
import subprocess
import json
import boto3


def generate_plaso_timeline(evidence_path: str, output_plaso: str):
    """Runs log2timeline (Plaso) over memory dump artifacts."""
    print(f"[*] Running Plaso log2timeline on {evidence_path}...")
    cmd = ["log2timeline.py", "--storage-file", output_plaso, evidence_path]
    subprocess.run(cmd, check=True)
    print(f"[+] Plaso storage created: {output_plaso}")


def export_to_timesketch(plaso_file: str, sketch_id: str):
    """Uploads .plaso timeline file into Timesketch server via CLI/API."""
    print(f"[*] Ingesting {plaso_file} into Timesketch Sketch ID: {sketch_id}...")
    cmd = [
        "timesketch_importer",
        "--sketch-id", sketch_id,
        "--file", plaso_file
    ]
    subprocess.run(cmd, check=True)
    print(f"[+] Successfully synced timeline to Timesketch!")


if __name__ == '__main__':
    evidence_dir = "/tmp/evidence"
    plaso_out = "/tmp/investigation.plaso"
    sketch_id = os.environ.get("TIMESKETCH_SKETCH_ID", "1")
    if os.path.exists(evidence_dir):
        generate_plaso_timeline(evidence_dir, plaso_out)
        if os.path.exists(plaso_out):
            export_to_timesketch(plaso_out, sketch_id)
