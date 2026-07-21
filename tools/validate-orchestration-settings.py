#!/usr/bin/env python3
"""
Validate orchestration settings against JSON schema.

Usage:
    validate-orchestration-settings.py [--settings YAML_FILE] [--fail-fast]

Exit codes:
    0 = Valid
    1 = Invalid (schema violation)
    2 = File not found
    3 = JSON schema not found
"""

import sys
import json
import yaml
import jsonschema
import argparse
import os
from pathlib import Path


def load_schema(schema_path="schemas/orchestration-settings.schema.json"):
    """Load JSON schema from disk."""
    schema_file = Path(schema_path)
    if not schema_file.exists():
        # Try relative to workspace
        workspace = Path.home() / ".openclaw" / "workspace"
        schema_file = workspace / schema_path
    
    if not schema_file.exists():
        print(f"ERROR: Schema file not found: {schema_file}", file=sys.stderr)
        sys.exit(3)
    
    with open(schema_file, "r", encoding="utf-8") as f:
        return json.load(f)


def load_settings(settings_path):
    """Load YAML settings file from disk."""
    settings_file = Path(settings_path).expanduser()
    
    if not settings_file.exists():
        print(f"ERROR: Settings file not found: {settings_file}", file=sys.stderr)
        sys.exit(2)
    
    with open(settings_file, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve_environment_variables(settings):
    """
    Resolve ${VAR_NAME} style environment variable references.
    
    Args:
        settings: Dictionary of settings
    
    Returns:
        Dictionary with environment variables resolved
    """
    resolved = {}
    
    for key, val in settings.items():
        if isinstance(val, str) and val.startswith("${") and val.endswith("}"):
            env_var = val[2:-1]
            resolved_val = os.environ.get(env_var, "")
            resolved[key] = resolved_val
            
            if not resolved_val:
                print(
                    f"WARNING: Environment variable ${{{env_var}}} is not set (referenced by {key})",
                    file=sys.stderr
                )
        else:
            resolved[key] = val
    
    return resolved


def validate(settings_path, schema_path="schemas/orchestration-settings.schema.json", fail_fast=True):
    """
    Validate settings file against schema.
    
    Args:
        settings_path: Path to settings.yaml
        schema_path: Path to JSON schema
        fail_fast: If True, exit with code 1 on validation failure
    
    Returns:
        Tuple (is_valid, error_message)
    """
    try:
        schema = load_schema(schema_path)
        settings = load_settings(settings_path)
        resolved_settings = resolve_environment_variables(settings)
        
        # Validate against schema
        jsonschema.validate(instance=resolved_settings, schema=schema)
        print(f"✓ Settings valid: {settings_path}", file=sys.stderr)
        return True, None
        
    except jsonschema.ValidationError as e:
        error_msg = f"✗ Settings invalid: {e.message}"
        print(error_msg, file=sys.stderr)
        if fail_fast:
            sys.exit(1)
        return False, error_msg
    
    except jsonschema.SchemaError as e:
        error_msg = f"✗ Schema error: {e.message}"
        print(error_msg, file=sys.stderr)
        if fail_fast:
            sys.exit(1)
        return False, error_msg


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Validate orchestration settings against schema"
    )
    parser.add_argument(
        "--settings",
        default="settings.yaml",
        help="Path to settings.yaml file (default: settings.yaml)"
    )
    parser.add_argument(
        "--schema",
        default="schemas/orchestration-settings.schema.json",
        help="Path to JSON schema (default: schemas/orchestration-settings.schema.json)"
    )
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        default=True,
        help="Exit with code 1 on validation failure (default: True)"
    )
    parser.add_argument(
        "--no-fail-fast",
        action="store_false",
        dest="fail_fast",
        help="Return validation result without exiting"
    )
    
    args = parser.parse_args()
    
    is_valid, error_msg = validate(
        args.settings,
        args.schema,
        fail_fast=args.fail_fast
    )
    
    sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()
