import os
import re
from typing import Dict

def extract_metadata(skill_file: str) -> Dict[str, str]:
    metadata = {}
    with open(skill_file, 'r') as f:
        for line in f:
            if line.startswith('name:'):
                metadata['name'] = line.split(':')[1].strip()
            elif line.startswith('description:'):
                metadata['description'] = line.split(':')[1].strip()
            elif line.startswith('purpose:'):
                metadata['purpose'] = line.split(':')[1].strip()
            elif line.startswith('trigger phrases:'):
                metadata['trigger_phrases'] = line.split(':')[1].strip().split(',')
            elif line.startswith('domain tags:'):
                metadata['domain_tags'] = line.split(':')[1].strip().split(',')
    return metadata


def normalize_query(query: str) -> List[str]:
    # Normalize query text
    return re.findall(r'\w+', query.lower())


def clear_database(db_path: str):
    if os.path.exists(db_path):
        os.remove(db_path)