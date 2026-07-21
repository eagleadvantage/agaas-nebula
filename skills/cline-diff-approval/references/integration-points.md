# Integration Points

### Slack Workspace Setup

1. Create bot with these scopes:
   - `chat:write`
   - `chat:write.public`
   - `reactions:read`
   - `interactions:write`

2. Create webhook URL for approval buttons:
   - Configure Interactive Components with request URL pointing to n8n workflow

### n8n Configuration

1. Create credentials:
   - Slack bot token
   - File system access (SSH or local)

2. Install Python libraries:
   ```bash
   pip install difflib  # Built-in, no install needed
   ```

---
