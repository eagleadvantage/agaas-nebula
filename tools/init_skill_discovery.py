import os
import sqlite3
from tools.skill_discovery_utils import extract_metadata

def initialize_skills_index(db_path: str):
    if not os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        create_table_query = '''CREATE TABLE IF NOT EXISTS skills (
                                           id INTEGER PRIMARY KEY,
                                           name TEXT NOT NULL,
                                           description TEXT NOT NULL,
                                           purpose TEXT NOT NULL,
                                           trigger_phrases TEXT NOT NULL,
                                           domain_tags TEXT NOT NULL);'''
        conn.execute(create_table_query)
        conn.commit()
        # process directory for `.SKILL.md` files
        for root, dirs, files in os.walk('skills'):
            for file in files:
                if file.endswith('SKILL.md'):
                    skill_file_path = os.path.join(root, file)
                    metadata = extract_metadata(skill_file_path)
                    index_skill(metadata)
        conn.close()
        print('Skills indexed:')
        return
    else:
        print('Database already exists.')

if __name__ == '__main__':
    db_path = 'state/skill_discovery.db'
    initialize_skills_index(db_path)
