import json, glob

findings = {}

for fpath in sorted(glob.glob("/tmp/wf_*.json")):
    with open(fpath) as f:
        wf = json.load(f)

    wf_id = wf.get("id", "?")
    wf_name = wf.get("name", "?")
    active = wf.get("active", False)
    nodes = wf.get("nodes", [])
    connections = wf.get("connections", {})

    issues = []

    # 1. Dangling outputs - nodes with no outgoing connections
    terminal_types = {
        "n8n-nodes-base.noOp",
        "n8n-nodes-base.respondToWebhook",
        "n8n-nodes-base.stopAndError",
        "n8n-nodes-base.stickyNote",
        "n8n-nodes-base.slack",  # Slack is often terminal (notify and done)
    }
    trigger_types = {
        "n8n-nodes-base.scheduleTrigger",
        "n8n-nodes-base.cron",
        "n8n-nodes-base.webhook",
        "n8n-nodes-base.slackTrigger",
    }
    connected_sources = set(connections.keys())
    for node in nodes:
        ntype = node.get("type", "")
        nname = node.get("name", "")
        if ntype in terminal_types or ntype in trigger_types:
            continue
        if nname not in connected_sources:
            issues.append(f"DANGLING_OUTPUT: '{nname}' ({ntype.split('.')[-1]}) has no outgoing connections")

    # 2. SSH/executeCommand nodes with no error handling
    for node in nodes:
        if node.get("type") == "n8n-nodes-base.executeCommand":
            nname = node.get("name", "")
            settings = node.get("settings", {})
            on_error = node.get("onError", "")
            if not settings.get("continueOnFail") and on_error not in ("continueRegularOutput", "continueErrorOutput"):
                issues.append(f"SSH_NO_ERROR_BRANCH: '{nname}' SSH/exec node has no error handling")

    # 3. Slack nodes with wrong resource or missing select field
    for node in nodes:
        if node.get("type") == "n8n-nodes-base.slack":
            nname = node.get("name", "")
            params = node.get("parameters", {})
            resource = params.get("resource", "")
            select = params.get("select", "")
            if resource == "channel":
                issues.append(f"SLACK_WRONG_RESOURCE: '{nname}' uses resource=channel (should be resource=message)")
            elif resource == "message" and not select:
                issues.append(f"SLACK_MISSING_SELECT: '{nname}' message node missing required 'select' field")

    # 4. Code nodes with .split() on potentially empty strings
    for node in nodes:
        if node.get("type") in {"n8n-nodes-base.code", "n8n-nodes-base.function"}:
            nname = node.get("name", "")
            params = node.get("parameters", {})
            code = params.get("jsCode", params.get("functionCode", ""))
            if ".split(" in code and "|| []" not in code and "|| ''" not in code and "trim()" not in code:
                issues.append(f"POTENTIAL_SPLIT_CRASH: '{nname}' uses .split() without empty-string guard")

    # 5. If nodes with no false-branch (silent drops)
    for node in nodes:
        if node.get("type") == "n8n-nodes-base.if":
            nname = node.get("name", "")
            node_conns = connections.get(nname, {})
            main_outputs = node_conns.get("main", [])
            if len(main_outputs) < 2 or not main_outputs[1]:
                issues.append(f"IF_NO_FALSE_BRANCH: '{nname}' IF node has no false-branch — items silently dropped")

    # 6. Switch nodes with no fallback
    for node in nodes:
        if node.get("type") == "n8n-nodes-base.switch":
            nname = node.get("name", "")
            params = node.get("parameters", {})
            fallback = params.get("fallbackOutput", "none")
            if fallback == "none":
                issues.append(f"SWITCH_NO_FALLBACK: '{nname}' Switch node has fallbackOutput=none — unmatched items dropped silently")

    # 7. HTTP Request nodes with no error handling
    for node in nodes:
        if node.get("type") == "n8n-nodes-base.httpRequest":
            nname = node.get("name", "")
            settings = node.get("settings", {})
            on_error = node.get("onError", "")
            if not settings.get("continueOnFail") and on_error not in ("continueRegularOutput", "continueErrorOutput"):
                issues.append(f"HTTP_NO_ERROR_BRANCH: '{nname}' HTTP Request has no error handling")

    findings[wf_id] = {
        "name": wf_name,
        "active": active,
        "node_count": len(nodes),
        "issues": issues
    }

# Print summary
print("=" * 80)
print("WORKFLOW STRUCTURAL AUDIT REPORT")
print("=" * 80)
total_issues = 0
for wf_id, data in findings.items():
    issues = data["issues"]
    total_issues += len(issues)
    status = "ACTIVE" if data["active"] else "inactive"
    icon = "WARNING" if issues else "OK"
    print(f"\n[{icon}] [{status}] {data['name']} ({wf_id}) - {data['node_count']} nodes")
    for iss in issues:
        print(f"    * {iss}")

print(f"\n{'=' * 80}")
print(f"TOTAL: {len(findings)} workflows audited, {total_issues} issues found")
